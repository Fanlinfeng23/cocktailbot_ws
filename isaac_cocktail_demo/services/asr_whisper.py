import whisper
import sounddevice as sd
import numpy as np
import queue, sys, os

_model = None

def _load():
    global _model
    if _model is None:
        _model = whisper.load_model("small")  # 依显存可换 tiny/base/small/medium
    return _model

def transcribe_from_file(wav_path:str)->str:
    model = _load()
    result = model.transcribe(wav_path, language="zh")
    return result.get("text","").strip()

def transcribe_from_mic(seconds=5, samplerate=16000)->str:
    model = _load()
    q = queue.Queue()

    def callback(indata, frames, time, status):
        q.put(indata.copy())

    audio = []
    with sd.InputStream(channels=1, samplerate=samplerate, callback=callback):
        sd.sleep(int(seconds*1000))
        while not q.empty():
            audio.append(q.get())

    audio = np.concatenate(audio, axis=0).flatten()
    # 临时保存
    tmp = "tmp_record.wav"
    import soundfile as sf
    sf.write(tmp, audio, samplerate=samplerate)
    return transcribe_from_file(tmp)
