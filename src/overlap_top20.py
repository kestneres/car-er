# Пересечение cars-base и CarHub по моделям топ-20 марок.

import csv
import glob
import json
import re


def load(pattern):
    files = sorted(glob.glob(pattern))
    with open(files[-1], "r", encoding="utf-8") as f:
        return json.load(f)


def items(obj, k1, k2):
    if isinstance(obj, dict):
        return obj.get(k1) or obj.get(k2) or []
    return obj or []


def mkey(s):
    # Грубый ключ: верхний регистр, только буквы и цифры.
    return re.sub(r"[^0-9A-ZА-ЯЁ]", "", str(s or "").upper())


cb = {}
for b in load("data/raw/cars_base_2*[0-9].json")["data"]:
    cb[b["id"].upper()] = {mkey(m["name"]) for m in b["models"]}

ch_raw = load("data/raw/carhub_2*[0-9].json")["models_by_brand"]
ch = {}
for slug, resp in ch_raw.items():
    key = slug.upper().replace("-", "_")
    ch[key] = {mkey(m.get("name")) for m in items(resp, "data", "models")}

TOP20 = ["TOYOTA", "HYUNDAI", "KIA", "VAZ", "VOLKSWAGEN", "BMW", "MERCEDES",
         "AUDI", "SKODA", "NISSAN", "MAZDA", "FORD", "RENAULT", "MITSUBISHI",
         "SUBARU", "VOLVO", "HONDA", "SUZUKI", "LEXUS", "PORSCHE"]

rows = []
print(f"{'марка':14}{'cars-base':>10}{'carhub':>8}{'общих':>7}{'Jaccard':>9}")
for t in TOP20:
    a, c = cb.get(t), ch.get(t)
    if a is None or c is None:
        print(t, "нет в одном из источников: cars-base", a is not None,
              "carhub", c is not None)
        continue
    common = a & c
    jac = len(common) / len(a | c)
    rows.append([t, len(a), len(c), len(common), len(a - c), len(c - a),
                 round(jac, 3)])
    print(f"{t:14}{len(a):>10}{len(c):>8}{len(common):>7}{jac:>9.2f}")

with open("reports/overlap_top20.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["brand", "cars_base", "carhub", "common", "only_cars_base",
                "only_carhub", "jaccard"])
    w.writerows(rows)

print()
for t in ["TOYOTA", "HYUNDAI", "MERCEDES"]:
    if t in cb and t in ch:
        print(t, "только cars-base:", sorted(cb[t] - ch[t])[:12])
        print(t, "только carhub:", sorted(ch[t] - cb[t])[:12])