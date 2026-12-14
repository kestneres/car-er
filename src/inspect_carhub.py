import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "data" / "raw" / "carhub_2026-12-12.json"


def short(value, limit=500):
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + "..."


with open(path, encoding="utf-8") as f:
    d = json.load(f)

br = d["brands_response"]
print("brands_response:", type(br).__name__)
if isinstance(br, dict):
    for k, v in br.items():
        print(" ", k, "->", type(v).__name__,
              len(v) if hasattr(v, "__len__") else v)
        if isinstance(v, list) and v:
            print("    первый:", short(v[0]))
        elif k != "stats":
            print("    значение:", short(v))

mb = d["models_by_brand"]
print("\nmodels_by_brand:", type(mb).__name__, len(mb))
if isinstance(mb, dict):
    k = next(iter(mb))
    print(" первый ключ:", k, "->", type(mb[k]).__name__)
    print(" значение:", short(mb[k], 800))
elif isinstance(mb, list):
    print(" первый:", short(mb[0], 800))

meta = json.load(open(ROOT / "data" / "raw" / "carhub_2026-12-12_meta.json", encoding="utf-8"))
print("\nmeta:", short(meta, 1500))