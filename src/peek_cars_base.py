import requests

URL = "https://api.cars-base.ru/full"

response = requests.get(URL, timeout=60)
print("Код ответа:", response.status_code)
print("Content-Type:", response.headers.get("Content-Type"))
print("Размер, байт:", len(response.content))

data = response.json()
print("Тип корня:", type(data).__name__)

if isinstance(data, dict):
    print("Ключи корня:", list(data.keys()))
    for key, value in data.items():
        print(key, "->", type(value).__name__)
elif isinstance(data, list):
    print("Элементов в списке:", len(data))
    print("Первый элемент:", data[0])