# Профиль gor3a + пересечение с cars-base и CarHub по топ-20 маркам.

import glob
import json
import re
from collections import Counter

PATH = "data/raw/gor3a_vehicle_makes_models.json"   # ваше имя файла


def mkey(s):
    return re.sub(r"[^0-9A-ZА-ЯЁ]", "", str(s or "").upper())


def items(obj, k1, k2):
    if isinstance(obj, dict):
        return obj.get(k1) or obj.get(k2) or []
    return obj or []


def latest(pattern):
    with open(sorted(glob.glob(pattern))[-1], "r", encoding="utf-8") as f:
        return json.load(f)


with open(PATH, "r", encoding="utf-8") as f:
    groups = json.load(f)

g_models = {}
make_names = []
models_total = 0
no_years = 0
digit_models = 0
dup_models = 0
for grp in groups:
    for mk in grp.get("makes", []):
        make_names.append(mk.get("name"))
        key = mkey(mk.get("name"))
        names = [mkey(m.get("name")) for m in mk.get("models", [])]
        dup_models += len(names) - len(set(names))
        g_models.setdefault(key, set()).update(names)
        for m in mk.get("models", []):
            models_total += 1
            if m.get("yearStart") is None:
                no_years += 1
            if str(m.get("name", "")).strip().isdigit():
                digit_models += 1

cnt = Counter(mkey(n) for n in make_names)
print("Групп:", len(groups))
print("Марок (записей):", len(make_names), "| уникальных:", len(g_models))
print("Дубли марок:", {k: c for k, c in cnt.items() if c > 1})
print("Моделей:", models_total, "| без года:", no_years,
      "| цифровых:", digit_models, "| дублей внутри марки:", dup_models)

cb = {}
for b in latest("data/raw/cars_base_2*[0-9].json")["data"]:
    cb[b["id"].upper()] = {mkey(m["name"]) for m in b["models"]}
ch = {}
for slug, resp in latest("data/raw/carhub_2*[0-9].json")["models_by_brand"].items():
    ch[slug.upper().replace("-", "_")] = {
        mkey(m.get("name")) for m in items(resp, "data", "models")}

TOP = [("TOYOTA", "TOYOTA", ["TOYOTA"]), ("HYUNDAI", "HYUNDAI", ["HYUNDAI"]),
       ("KIA", "KIA", ["KIA"]), ("VAZ", "VAZ", ["LADA", "VAZ", "LADAVAZ"]),
       ("VOLKSWAGEN", "VOLKSWAGEN", ["VOLKSWAGEN"]), ("BMW", "BMW", ["BMW"]),
       ("MERCEDES", "MERCEDES", ["MERCEDESBENZ", "MERCEDES"]),
       ("AUDI", "AUDI", ["AUDI"]), ("SKODA", "SKODA", ["SKODA", "ŠKODA"]),
       ("NISSAN", "NISSAN", ["NISSAN"]), ("MAZDA", "MAZDA", ["MAZDA"]),
       ("FORD", "FORD", ["FORD"]), ("RENAULT", "RENAULT", ["RENAULT"]),
       ("MITSUBISHI", "MITSUBISHI", ["MITSUBISHI"]),
       ("SUBARU", "SUBARU", ["SUBARU"]), ("VOLVO", "VOLVO", ["VOLVO"]),
       ("HONDA", "HONDA", ["HONDA"]), ("SUZUKI", "SUZUKI", ["SUZUKI"]),
       ("LEXUS", "LEXUS", ["LEXUS"]), ("PORSCHE", "PORSCHE", ["PORSCHE"])]

print()
print(f"{'марка':12}{'gor3a':>7}{'cb':>6}{'ch':>6}{'g&cb':>7}{'g&ch':>7}  ключ gor3a")
for label, cid, cands in TOP:
    gkey = next((c for c in cands if c in g_models), None)
    g = g_models.get(gkey) if gkey else None
    a, c = cb.get(cid), ch.get(cid)
    if g is None:
        print(f"{label:12} нет в gor3a (искали {cands})")
        continue
    print(f"{label:12}{len(g):>7}{len(a):>6}{len(c):>6}"
          f"{len(g & a):>7}{len(g & c):>7}  {gkey}")