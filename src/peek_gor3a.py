import json

PATH = "data/raw/gor3a_vehicle_makes_models.json"

with open(PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

print("Тип корня:", type(data).__name__)
if isinstance(data, dict):
    print("Ключи:", list(data.keys())[:10])
    first_key = list(data.keys())[0]
    print("Пример:", first_key, "->", str(data[first_key])[:300])
else:
    print("Элементов:", len(data))
    print("Первый элемент:", json.dumps(data[0], ensure_ascii=False)[:400])