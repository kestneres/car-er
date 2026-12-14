import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def short(value, limit=300):
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + "..."


def describe(obj):
    if isinstance(obj, list):
        print(f"  тип: список, элементов: {len(obj)}")
        if obj:
            print("  первый элемент:", short(obj[0]))
    elif isinstance(obj, dict):
        print(f"  тип: словарь, ключей: {len(obj)}")
        print("  ключи (первые 10):", list(obj.keys())[:10])
        first_key = next(iter(obj), None)
        if first_key is not None:
            print("  первое значение:", short(obj[first_key]))


for path in sorted(DATA.rglob("*.json")):
    size_kb = path.stat().st_size // 1024
    print(f"\n{path.relative_to(ROOT)}  ({size_kb} КБ)")
    try:
        with open(path, encoding="utf-8") as f:
            describe(json.load(f))
    except Exception as exc:
        print("  ошибка чтения:", exc)