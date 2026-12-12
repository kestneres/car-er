

import hashlib
import json
import os
import time
from datetime import datetime

import requests

BASE = "https://carhubauto.ru/api/v2"
SOURCE = "carhub"
PAUSE = 0.6          
MAX_FAIL_SHARE = 0.05

os.makedirs("data/raw", exist_ok=True)
session = requests.Session()


def get_json(url, tries=3):
    last = None
    for attempt in range(1, tries + 1):
        try:
            r = session.get(url, timeout=(10, 60))
            if r.status_code == 429:
                wait = int(r.headers.get("Retry-After", 30))
                print("  429, жду", wait, "с")
                time.sleep(wait)
                continue
            r.raise_for_status()
            return r.json()
        except requests.exceptions.RequestException as e:
            last = e
            time.sleep(2 * attempt)
    raise RuntimeError(f"{url}: {last}")


def items(obj, key1, key2):
  
    if isinstance(obj, dict):
        return obj.get(key1) or obj.get(key2) or []
    return obj or []


brands_resp = get_json(f"{BASE}/catalog/brands")
brands = items(brands_resp, "data", "brands")
if len(brands) == 0:
    print("Список марок пуст, выгрузка не выполнена.")
    raise SystemExit(1)
print("Марок в списке:", len(brands))

models_by_brand = {}
failed = []
models_count = 0

for i, brand in enumerate(brands, 1):
    slug = brand.get("slug") or brand.get("id")
    try:
        resp = get_json(f"{BASE}/catalog/brands/{slug}/models")
        models_by_brand[slug] = resp
        n = len(items(resp, "data", "models"))
        models_count += n
        print(f"{i}/{len(brands)}: {slug} - {n} моделей")
    except Exception as e:
        failed.append({"slug": slug, "error": str(e)})
        print(f"{i}/{len(brands)}: {slug} - ОШИБКА: {e}")
    time.sleep(PAUSE)

if len(failed) / len(brands) > MAX_FAIL_SHARE:
    print("Слишком много ошибок, файл не сохраняю.")
    raise SystemExit(1)

payload = {"brands_response": brands_resp, "models_by_brand": models_by_brand}
canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True)
fingerprint = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

today = datetime.now().strftime("%Y-%m-%d")
data_file = f"data/raw/{SOURCE}_{today}.json"
meta_file = f"data/raw/{SOURCE}_{today}_meta.json"

with open(data_file, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

meta = {
    "source_name": SOURCE,
    "base_url": BASE,
    "ingested_at": datetime.now().isoformat(timespec="seconds"),
    "encoding": "utf-8",
    "size_bytes": len(canonical.encode("utf-8")),
    "data_sha256": fingerprint,
    "brands_count": len(brands),
    "brands_loaded": len(models_by_brand),
    "models_count": models_count,
    "failed_brands": failed,
}
with open(meta_file, "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)

print("Сохранено:", data_file)
print("Марок:", meta["brands_loaded"], "из", meta["brands_count"],
      "| Моделей:", models_count, "| Ошибок:", len(failed))
print("Хеш данных:", fingerprint[:16], "...")