# Модели, которые совпадали по грубому ключу, но перестали совпадать после normalize.py.

import glob
import json
import re

from normalize import normalize_make, normalize_model

GOR3A = "data/raw/gor3a_vehicle_makes_models.json"   # ваше имя файла


def crude(s):
    return re.sub(r"[^0-9A-ZА-ЯЁ]", "", str(s or "").upper())


def latest(p):
    with open(sorted(glob.glob(p))[-1], encoding="utf-8") as f:
        return json.load(f)


def items(o, k1, k2):
    return (o.get(k1) or o.get(k2) or []) if isinstance(o, dict) else (o or [])


src = {"cb": {}, "ch": {}, "g": {}}
for b in latest("data/raw/cars_base_2*[0-9].json")["data"]:
    src["cb"].setdefault(normalize_make(b["name"]), []).extend(
        m["name"] for m in b["models"])
ch = latest("data/raw/carhub_2*[0-9].json")
nm = {(b.get("slug") or b.get("id")): b.get("name")
      for b in items(ch["brands_response"], "data", "brands")}
for slug, resp in ch["models_by_brand"].items():
    src["ch"].setdefault(normalize_make(nm.get(slug) or slug), []).extend(
        m.get("name") for m in items(resp, "data", "models"))
with open(GOR3A, encoding="utf-8") as f:
    for grp in json.load(f):
        for mk in grp["makes"]:
            src["g"].setdefault(normalize_make(mk["name"]), []).extend(
                m["name"] for m in mk["models"])


def lost(a, b, brand, limit=10):
    ra, rb = src[a].get(brand, []), src[b].get(brand, [])
    na = {normalize_model(x, brand) for x in ra}
    nb = {normalize_model(x, brand) for x in rb}
    ca = {}
    for x in ra:
        ca.setdefault(crude(x), []).append(x)
    cb_ = {}
    for x in rb:
        cb_.setdefault(crude(x), []).append(x)
    out = []
    for k in set(ca) & set(cb_):
        xa, xb = ca[k][0], cb_[k][0]
        if normalize_model(xa, brand) != normalize_model(xb, brand):
            out.append((xa, xb, normalize_model(xa, brand), normalize_model(xb, brand)))
    print(f"\\n== {brand}: {a} vs {b}, потеряно пар: {len(out)}")
    for row in sorted(out)[:limit]:
        print("  ", row)


for brand in ["TOYOTA", "NISSAN", "AUDI", "KIA", "MAZDA"]:
    lost("cb", "g", brand)
lost("cb", "ch", "TOYOTA")
lost("cb", "ch", "VOLKSWAGEN")