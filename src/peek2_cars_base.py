import requests
import json

response = requests.get("https://api.cars-base.ru/full", timeout=60)
data = response.json()

print("=== meta ===")
print(json.dumps(data["meta"], ensure_ascii=False, indent=2))

brands = data["data"]
print()
print("Марок:", len(brands))

first = brands[0]
print()
print("=== Ключи первой марки ===")
print(list(first.keys()))

print()
print("=== Первая марка (без моделей) ===")
short = {}
for key, value in first.items():
    if key != "models":
        short[key] = value
print(json.dumps(short, ensure_ascii=False, indent=2))

models = first.get("models", [])
print()
print("Моделей у первой марки:", len(models))
if len(models) > 0:
    print("=== Первая модель ===")
    print(json.dumps(models[0], ensure_ascii=False, indent=2))