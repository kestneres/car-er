import glob
import json
import re
import unicodedata

PATH = "data/raw/gor3a_vehicle_makes_models.json"   # ваше имя файла


def mkey(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^0-9A-ZА-ЯЁ]", "", s.upper())


def latest(pattern):
    with open(sorted(glob.glob(pattern))[-1], "r", encoding="utf-8") as f:
        return json.load(f)


def items(obj, k1, k2):
    if isinstance(obj, dict):
        return obj.get(k1) or obj.get(k2) or []
    return obj or []


with open(PATH, "r", encoding="utf-8") as f:
    groups = json.load(f)

g = {}
for grp in groups:
    for mk in grp["makes"]:
        g[mkey(mk["name"])] = [m["name"] for m in mk["models"]]

cb = {b["id"].upper(): [m["name"] for m in b["models"]]
      for b in latest("data/raw/cars_base_2*[0-9].json")["data"]}
ch = {s.upper().replace("-", "_"): [m.get("name") for m in items(r, "data", "models")]
      for s, r in latest("data/raw/carhub_2*[0-9].json")["models_by_brand"].items()}

print("Марки gor3a со SKODA в ключе:", [k for k in g if "SKODA" in k])


def show(title, gkey, cid, n=12):
    print()
    print("=====", title)
    print("gor3a:     ", g.get(gkey, [])[:n])
    print("cars-base: ", cb.get(cid, [])[:n])
    print("carhub:    ", ch.get(cid, [])[:n])


show("MERCEDES", "MERCEDESBENZ", "MERCEDES")
show("PORSCHE", "PORSCHE", "PORSCHE")
show("TOYOTA", "TOYOTA", "TOYOTA")
show("VOLKSWAGEN", "VOLKSWAGEN", "VOLKSWAGEN")
show("LADA/VAZ", "LADA", "VAZ", 9)