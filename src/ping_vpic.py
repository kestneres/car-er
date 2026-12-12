import time
import requests

URL = "https://vpic.nhtsa.dot.gov/api/vehicles/GetAllMakes?format=json"

for attempt in range(1, 4):
    start = time.time()
    try:
        r = requests.get(URL, timeout=(10, 180))
        print(f"Попытка {attempt}: код {r.status_code}, "
              f"{len(r.content)} байт, {time.time() - start:.1f} с")
        if r.status_code == 200:
            print("Count:", r.json().get("Count"))
            break
    except requests.exceptions.RequestException as e:
        print(f"Попытка {attempt}: ошибка {type(e).__name__} "
              f"через {time.time() - start:.1f} с")
    time.sleep(10)