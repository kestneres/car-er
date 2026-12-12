# Профиль CarHub: структура, дубли, пропуски, топ-20 марок.

import glob
import json
import os
from collections import Counter

files = sorted(glob.glob("data/raw/carhub_2*[0-9].json"))
latest = files[-1]
print("Читаю файл:", latest)
with open(latest, "r", encoding="utf-8") as f:
    payload = json.load(f)


def items(obj, k1, k2):
    if isinstance(obj, dict):
        return obj.get(k1) or obj.get(k2) or []
    return obj or []


def empty(v):
    return v is None or str(v).strip() == ""


brands = items(payload["brands_response"], "data", "brands")
mbb = payload["models_by_brand"]

print("Ключи первой марки:", list(brands[0].keys()))
first_slug = brands[0].get("slug") or brands[0].get("id")
first_models = items(mbb[first_slug], "data", "models")
print("Ключи первой модели:", list(first_models[0].keys()))
print("Пример модели:", json.dumps(first_models[0], ensure_ascii=False))

slugs = [b.get("slug") or b.get("id") for b in brands]
slug_count = Counter(slugs)
dup_slugs = {s: c for s, c in slug_count.items() if c > 1}

models_total = 0
models_no_name = 0
digit_models = 0
dup_models = 0
brands_no_name = sum(1 for b in brands if empty(b.get("name")))

for slug, resp in mbb.items():
    ms = items(resp, "data", "models")
    models_total += len(ms)
    names = Counter((m.get("slug") or m.get("id")) for m in ms)
    dup_models += sum(1 for c in names.values() if c > 1)
    for m in ms:
        n = m.get("name") or m.get("title")
        if empty(n):
            models_no_name += 1
        elif str(n).strip().isdigit():
            digit_models += 1

TOP20 = ["toyota", "hyundai", "kia", "vaz", "volkswagen", "bmw", "mercedes",
         "audi", "skoda", "nissan", "mazda", "ford", "renault", "mitsubishi",
         "subaru", "volvo", "honda", "suzuki", "lexus", "porsche"]
top = {}
for t in TOP20:
    top[t] = len(items(mbb[t], "data", "models")) if t in mbb else None

profile = {
    "file": latest,
    "brands_in_list": len(brands),
    "unique_brand_slugs": len(set(slugs)),
    "duplicate_brand_slugs": dup_slugs,
    "brands_without_name": brands_no_name,
    "models_unique_brands_total": models_total,
    "models_without_name": models_no_name,
    "digit_only_models": digit_models,
    "duplicate_model_slugs_within_brand": dup_models,
    "top20_models_count": top,
}
os.makedirs("reports", exist_ok=True)
with open("reports/carhub_profile.json", "w", encoding="utf-8") as f:
    json.dump(profile, f, ensure_ascii=False, indent=2)
print(json.dumps(profile, ensure_ascii=False, indent=2))