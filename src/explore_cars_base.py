# Профиль cars-base: дубли, пропуски, наличие топ-20 марок.

import glob
import json
import os
from collections import Counter

files = sorted(glob.glob("data/raw/cars_base_2*[0-9].json"))
latest = files[-1]
print("Читаю файл:", latest)

with open(latest, "r", encoding="utf-8") as f:
    brands = json.load(f)["data"]


def key(s):
    # Грубый ключ для поиска дублей: верхний регистр, без лишних пробелов.
    return " ".join((s or "").upper().split())


def empty(v):
    return v is None or str(v).strip() == ""


brand_keys = Counter(key(b.get("name")) for b in brands)
dup_brands = {k: c for k, c in brand_keys.items() if c > 1}

models_total = 0
brands_no_models = 0
brands_no_cyr = 0
models_no_cyr = 0
models_no_years = 0
digit_models = 0
dup_models = []
cyr_with_brand = 0
class_counter = Counter()

for b in brands:
    ms = b.get("models", [])
    if len(ms) == 0:
        brands_no_models += 1
    if empty(b.get("cyrillic_name")):
        brands_no_cyr += 1

    seen = Counter(key(m.get("name")) for m in ms)
    for k, c in seen.items():
        if c > 1:
            dup_models.append((b.get("name"), k, c))

    brand_cyr = key(b.get("cyrillic_name"))
    for m in ms:
        models_total += 1
        if empty(m.get("cyrillic_name")):
            models_no_cyr += 1
        elif brand_cyr and key(m["cyrillic_name"]).startswith(brand_cyr + " "):
            cyr_with_brand += 1
        if empty(m.get("year_from")):
            models_no_years += 1
        if str(m.get("name", "")).strip().isdigit():
            digit_models += 1
        class_counter[m.get("class")] += 1

TOP20 = ["TOYOTA", "HYUNDAI", "KIA", "LADA", "VOLKSWAGEN", "BMW",
         "MERCEDES-BENZ", "AUDI", "SKODA", "NISSAN", "MAZDA", "FORD",
         "RENAULT", "MITSUBISHI", "SUBARU", "VOLVO", "HONDA", "SUZUKI",
         "LEXUS", "PORSCHE"]
by_name = {key(b.get("name")): b for b in brands}
top_report = {}
for t in TOP20:
    b = by_name.get(t)
    top_report[t] = len(b["models"]) if b else None

profile = {
    "file": latest,
    "brands": len(brands),
    "models": models_total,
    "brands_without_models": brands_no_models,
    "brands_without_cyrillic": brands_no_cyr,
    "models_without_cyrillic": models_no_cyr,
    "models_without_year_from": models_no_years,
    "digit_only_models": digit_models,
    "duplicate_brand_names": dup_brands,
    "duplicate_model_names_within_brand": len(dup_models),
    "models_cyrillic_starts_with_brand": cyr_with_brand,
    "top20_models_count": top_report,
    "model_classes": dict(class_counter),
}

os.makedirs("reports", exist_ok=True)
with open("reports/cars_base_profile.json", "w", encoding="utf-8") as f:
    json.dump(profile, f, ensure_ascii=False, indent=2)

print(json.dumps(profile, ensure_ascii=False, indent=2))
print("Примеры дублей моделей:", dup_models[:10])