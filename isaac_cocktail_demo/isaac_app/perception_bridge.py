import requests, base64, os, cv2

class PerceptionBridge:
    def __init__(self, host="http://127.0.0.1:5109"):
        self.host = host

    def detect_once(self, img_path):
        r = requests.post(self.host + "/detect", json={"img_path": img_path}, timeout=30)
        return r.json()

    def asr(self, wav_path=None, text=None):
        if text is not None:
            # 直接走 NLU
            return {"text": text}
        r = requests.post(self.host + "/asr", json={"wav_path": wav_path}, timeout=120)
        return r.json()

    def nlu(self, text):
        r = requests.post(self.host + "/nlu", json={"text": text}, timeout=30)
        return r.json()
