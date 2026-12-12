import glob
import json

files = sorted(glob.glob("data/raw/cars_base_2*[0-9].json"))
with open(files[-1], "r", encoding="utf-8") as f:
    brands = json.load(f)["data"]

print("=== Марки, похожие на Lada / ВАЗ ===")
for b in brands:
    text = (b["name"] + " " + (b.get("cyrillic_name") or "")).upper()
    if "LADA" in text or "ЛАДА" in text or "VAZ" in text or "ВАЗ" in text:
        print(b["id"], "|", b["name"], "|", b["cyrillic_name"], "|", len(b["models"]), "моделей")

print()
print("=== Марка без кириллического названия ===")
for b in brands:
    c = b.get("cyrillic_name")
    if c is None or str(c).strip() == "":
        print(b["id"], "|", b["name"], "|", b["country"])

print()
print("=== 15 цифровых моделей (марка | name | cyrillic_name) ===")
n = 0
for b in brands:
    for m in b["models"]:
        if m["name"].strip().isdigit() and n < 15:
            print(b["name"], "|", m["name"], "|", m["cyrillic_name"])
            n += 1

print()
print("=== Марки, где name содержит дефис или пробел (первые 15) ===")
n = 0
for b in brands:
    if ("-" in b["name"] or " " in b["name"]) and n < 15:
        print(b["id"], "|", b["name"], "|", b["cyrillic_name"])
        n += 1