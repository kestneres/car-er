# Выгрузка cars-base в слой raw: данные + паспорт источника.

import hashlib
import json
import os
from datetime import datetime

import requests

URL = "https://api.cars-base.ru/full"
SOURCE = "cars_base"

os.makedirs("data/raw", exist_ok=True)

response = requests.get(URL, timeout=60)
print("Код ответа:", response.status_code)
if response.status_code != 200:
    print("Ошибка, выгрузка не выполнена.")
    raise SystemExit(1)

payload = response.json()
brands = payload["data"]

# Хеш считаем только от данных, без meta: она меняется при каждом запросе.
canonical = json.dumps(brands, ensure_ascii=False, sort_keys=True)
fingerprint = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

# Дату обновления источника берём как максимум updated_at.
dates = []
models_count = 0
for brand in brands:
    dates.append(brand.get("updated_at") or "")
    for model in brand.get("models", []):
        models_count += 1
        dates.append(model.get("updated_at") or "")
source_last_update = max(dates)

today = datetime.now().strftime("%Y-%m-%d")
data_file = f"data/raw/{SOURCE}_{today}.json"
meta_file = f"data/raw/{SOURCE}_{today}_meta.json"

with open(data_file, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

meta = {
    "source_name": SOURCE,
    "url": URL,
    "ingested_at": datetime.now().isoformat(timespec="seconds"),
    "status_code": response.status_code,
    "encoding": response.encoding,
    "content_type": response.headers.get("Content-Type"),
    "size_bytes": len(response.content),
    "data_sha256": fingerprint,
    "brands_count": len(brands),
    "models_count": models_count,
    "source_last_update": source_last_update,
    "api_meta": payload.get("meta"),
}

with open(meta_file, "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)

print("Сохранено:", data_file)
print("Марок:", meta["brands_count"], "| Моделей:", meta["models_count"])
print("Последнее обновление в источнике:", source_last_update)
print("Хеш данных:", fingerprint[:16], "...")