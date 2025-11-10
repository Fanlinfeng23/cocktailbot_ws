import yaml
import re

class NLU:
    def __init__(self, recipes_yaml, classes_yaml):
        with open(recipes_yaml, "r", encoding="utf-8") as f:
            self.recipes = yaml.safe_load(f)
        with open(classes_yaml, "r", encoding="utf-8") as f:
            self.classes = yaml.safe_load(f)
        # 建立别名索引
        self.drink_map = {}
        for key, val in self.recipes["drinks"].items():
            for n in [key.replace("_"," "), key] + val.get("cn_names",[]):
                self.drink_map[n.lower()] = key

    def parse(self, text:str):
        t = text.strip().lower()
        # 1) 找饮品
        drink = None
        for k in self.drink_map:
            if k in t:
                drink = self.drink_map[k]
                break
        # 2) 附加参数：冰块/去冰、微糖等（示例）
        ice = None
        if "不要冰" in text or "去冰" in text:
            ice = False
        elif "加冰" in text or "多冰" in text:
            ice = True

        return {
            "ok": drink is not None,
            "drink": drink,
            "ice": ice,
            "raw_text": text
        }
