from ultralytics import YOLO
import os, cv2, time

# 你可以用开箱即用的 yolov8n.pt（含 person）并微调/自定义瓶/杯类
# 为了演示，默认用通用模型+名称后处理。实际最好训练带细类标签的模型。
class Detector:
    def __init__(self, weights="yolov8n.pt", conf=0.35):
        self.model = YOLO(weights)
        self.conf = conf

    def detect(self, img_path=None, img=None):
        if img is None:
            img = cv2.imread(img_path)
        res = self.model.predict(source=img, conf=self.conf, verbose=False)[0]
        out = []
        for b in res.boxes:
            c = int(b.cls)
            name = res.names[c]
            x1,y1,x2,y2 = map(float, b.xyxy[0].tolist())
            out.append({"name": name, "bbox":[x1,y1,x2,y2], "score": float(b.conf)})
        return {"objects": out, "width": img.shape[1], "height": img.shape[0]}
