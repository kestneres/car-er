import json
import requests

BASE = "https://vpic.nhtsa.dot.gov/api/vehicles"

r = requests.get(BASE + "/GetAllMakes?format=json", timeout=60)
print("Код ответа:", r.status_code)
print("Content-Type:", r.headers.get("Content-Type"))
print("Размер, байт:", len(r.content))

data = r.json()
print("Ключи корня:", list(data.keys()))
print("Count:", data.get("Count"))
print("Message:", data.get("Message"))

results = data["Results"]
print("Записей в Results:", len(results))
print("Первые 3 записи:")
for item in results[:3]:
    print(json.dumps(item, ensure_ascii=False))

wanted = ["TOYOTA", "HYUNDAI", "KIA", "LADA", "VOLKSWAGEN", "MERCEDES-BENZ", "LAND ROVER"]
names = {}
for item in results:
    names[item["Make_Name"].strip().upper()] = item
print()
for w in wanted:
    print(w, "->", names.get(w))

r2 = requests.get(BASE + "/GetModelsForMake/toyota?format=json", timeout=60)
print()
print("Toyota models, код:", r2.status_code)
d2 = r2.json()
print("Count:", d2.get("Count"))
for item in d2["Results"][:3]:
    print(json.dumps(item, ensure_ascii=False))