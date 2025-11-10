from flask import Flask, request, jsonify
from threading import Thread
from nlu import NLU
from detector import Detector
from asr_whisper import transcribe_from_mic, transcribe_from_file

app = Flask(__name__)
nlu = NLU("config/recipes.yaml", "config/classes.yaml")
detector = Detector()  # YOLO

@app.route("/asr", methods=["POST"])
def asr():
    data = request.json or {}
    wav = data.get("wav_path")
    if wav:
        text = transcribe_from_file(wav)
    else:
        # 若无麦克风，可前端传文本；或这里返回错误
        text = transcribe_from_mic()  # 可能在云端不可用
    return jsonify({"text": text})

@app.route("/nlu", methods=["POST"])
def nlu_route():
    data = request.json
    text = data["text"]
    parsed = nlu.parse(text)
    return jsonify(parsed)

@app.route("/detect", methods=["POST"])
def detect_route():
    data = request.json or {}
    img_path = data.get("img_path", None)
    # 或者直接传bytes / base64，这里简单用路径
    res = detector.detect(img_path=img_path)
    return jsonify(res)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5109)
