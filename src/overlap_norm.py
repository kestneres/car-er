import csv
import glob
import json
import re
from itertools import combinations

from normalize import normalize_make, normalize_model, model_compact

GOR3A = "data/raw/gor3a_vehicle_makes_models.json"


def crude(s):
    return re.sub(r"[^0-9A-ZА-ЯЁ]", "", str(s or "").upper())


def latest(pattern):
    with open(sorted(glob.glob(pattern))[-1], encoding="utf-8") as f:
        return json.load(f)


def items(obj, k1, k2):
    if isinstance(obj, dict):
        return obj.get(k1) or obj.get(k2) or []
    return obj or []


src = {"cb": {}, "ch": {}, "g": {}}

for b in latest("data/raw/cars_base_2*[0-9].json")["data"]:
    mk = normalize_make(b["name"])
    src["cb"].setdefault(mk, []).extend(m["name"] for m in b["models"])

ch = latest("data/raw/carhub_2*[0-9].json")
names = {}
for b in items(ch["brands_response"], "data", "brands"):
    names[b.get("slug") or b.get("id")] = b.get("name")
for slug, resp in ch["models_by_brand"].items():
    mk = normalize_make(names.get(slug) or slug)
    src["ch"].setdefault(mk, []).extend(
        m.get("name") for m in items(resp, "data", "models"))

with open(GOR3A, encoding="utf-8") as f:
    for grp in json.load(f):
        for mk_item in grp["makes"]:
            mk = normalize_make(mk_item["name"])
            src["g"].setdefault(mk, []).extend(
                m["name"] for m in mk_item["models"])

TOP20 = ["TOYOTA", "HYUNDAI", "KIA", "LADA", "VOLKSWAGEN", "BMW",
         "MERCEDES BENZ", "AUDI", "SKODA", "NISSAN", "MAZDA", "FORD",
         "RENAULT", "MITSUBISHI", "SUBARU", "VOLVO", "HONDA", "SUZUKI",
         "LEXUS", "PORSCHE"]
PAIRS = list(combinations(["cb", "ch", "g"], 2))

rows = []
tot = {p: [0, 0, 0] for p in PAIRS}
for mk in TOP20:
    row = [mk]
    for a, b in PAIRS:
        ra, rb = src[a].get(mk, []), src[b].get(mk, [])
        raw_c = len({crude(x) for x in ra} & {crude(x) for x in rb})
        norm_c = len({normalize_model(x, mk) for x in ra} &
                     {normalize_model(x, mk) for x in rb})
        comp_c = len({model_compact(normalize_model(x, mk)) for x in ra} &
                     {model_compact(normalize_model(x, mk)) for x in rb})
        row += [raw_c, norm_c, comp_c]
        tot[(a, b)][0] += raw_c
        tot[(a, b)][1] += norm_c
        tot[(a, b)][2] += comp_c
    rows.append(row)

head = ["brand"] + [f"{a}&{b}_{k}" for a, b in PAIRS for k in ("raw", "norm", "comp")]
print(" | ".join(head))
for r in rows:
    print(" | ".join(str(x) for x in r))
print()
for p, (r, n, c) in tot.items():
    print(f"{p[0]}&{p[1]}: raw={r} -> norm={n} -> compact={c}")

with open("reports/overlap_norm.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(head)
    w.writerows(rows)