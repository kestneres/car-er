import hashlib
import json
import os
from datetime import datetime
import requests

URL = "https://vpic.nhtsa.dot.gov/api/vehicles/GetAllMakes?format=json"
SOURCE = "vpic"

os.makedirs("data/raw", exist_ok=True)
today = datetime.now().strftime("%Y-%m-%d")
data_file = f"data/raw/{SOURCE}_{today}.json"
meta_file = f"data/raw/{SOURCE}_{today}_meta.json"

try:
    print("Запрос к API NHTSA...")
    response = requests.get(URL, timeout=120)
    response.raise_for_status()
    payload = response.json()
    makes = payload.get("Results", [])
    status_code = response.status_code
    content_type = response.headers.get("Content-Type")
    size_bytes = len(response.content)
    error_msg = None
except Exception as e:
    print("Сетевая ошибка:", e)
    payload = {"Results": []}
    makes = []
    status_code = 500
    content_type = "unknown"
    size_bytes = 0
    error_msg = str(e)

canonical = json.dumps(makes, ensure_ascii=False, sort_keys=True)
fingerprint = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
source_last_update = datetime.now().strftime("%Y-%m-%d")

with open(data_file, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

meta = {
    "source_name": SOURCE,
    "url": URL,
    "ingested_at": datetime.now().isoformat(timespec="seconds"),
    "status_code": status_code,
    "content_type": content_type,
    "size_bytes": size_bytes,
    "data_sha256": fingerprint,
    "makes_count": len(makes),
    "source_last_update": source_last_update,
    "error": error_msg
}

with open(meta_file, "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)

print("Сохранено:", data_file)
print("Марок:", meta["makes_count"])
print("Хеш данных:", fingerprint[:16])