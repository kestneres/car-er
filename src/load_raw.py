import hashlib
import json
from pathlib import Path

import psycopg2
from psycopg2.extras import Json, execute_values

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

DB = dict(host="localhost", port=5432, dbname="car_er", user="postgres")
# пароль берётся из переменной окружения PGPASSWORD


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def without(d, *keys):
    return {k: v for k, v in d.items() if k not in keys}


# Каждый парсер возвращает строки (record_type, parent_key, record_key, payload)
def parse_carhub(data):
    rows = []
    for b in data["brands_response"]["data"]:
        rows.append(("make", None, b.get("slug"), b))
    for slug, entry in data["models_by_brand"].items():
        for m in entry.get("models", []):
            rows.append(("model", slug, m.get("id"), m))
    return rows


def parse_cars_base(data):
    rows = []
    for mk in data["data"]:
        rows.append(("make", None, mk.get("id"), without(mk, "models")))
        for m in mk.get("models") or []:
            rows.append(("model", m.get("mark_id") or mk.get("id"), m.get("id"), m))
    return rows


def parse_gor3a(data):
    rows = []
    for grp in data:
        for mk in grp.get("makes", []):
            payload = without(mk, "models")
            payload["group"] = grp.get("group")
            rows.append(("make", None, mk.get("name"), payload))
            for m in mk.get("models") or []:
                rows.append(("model", mk.get("name"), m.get("name"), m))
    return rows


SOURCES = [
    dict(code="carhub", file="carhub_2026-12-12.json",
         meta="carhub_2026-12-12_meta.json", parser=parse_carhub),
    dict(code="cars_base", file="cars_base_2026-12-12.json",
         meta="cars_base_2026-12-12_meta.json", parser=parse_cars_base),
    dict(code="gor3a", file="gor3a_vehicle_makes_models.json",
         meta=None, parser=parse_gor3a),
]


def load_source(conn, src):
    path = RAW / src["file"]
    digest = sha256_file(path)
    cur = conn.cursor()

    cur.execute(
        "SELECT load_id FROM raw.source_load WHERE source_code=%s AND data_sha256=%s",
        (src["code"], digest),
    )
    found = cur.fetchone()
    if found:
        print(f"{src['code']}: уже загружен (load_id={found[0]}), пропуск")
        return

    rows = src["parser"](read_json(path))
    n_make = sum(1 for r in rows if r[0] == "make")
    n_model = len(rows) - n_make

    notes = "meta: нет, источник GitHub"
    source_last_update = None
    if src["meta"]:
        meta = read_json(RAW / src["meta"])
        notes = (f"sha256 ответа по meta: {meta.get('data_sha256')}; "
                 f"meta brands={meta.get('brands_count')}, "
                 f"models={meta.get('models_count')}")
        source_last_update = meta.get("ingested_at")

    cur.execute(
        """INSERT INTO raw.source_load
           (source_code, file_name, data_sha256, source_last_update,
            brands_count, models_count, notes)
           VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING load_id""",
        (src["code"], src["file"], digest, source_last_update,
         n_make, n_model, notes),
    )
    load_id = cur.fetchone()[0]

    counters = {"make": 0, "model": 0}
    values = []
    for rtype, parent, key, payload in rows:
        counters[rtype] += 1
        values.append((load_id, src["code"], rtype, counters[rtype],
                       parent, key, Json(payload)))

    execute_values(
        cur,
        """INSERT INTO raw.source_record
           (load_id, source_code, record_type, position,
            parent_key, record_key, payload) VALUES %s""",
        values, page_size=500,
    )
    print(f"{src['code']}: load_id={load_id}, марок={n_make}, моделей={n_model}")


def main():
    for src in SOURCES:
        conn = psycopg2.connect(**DB)
        try:
            load_source(conn, src)
            conn.commit()
        except Exception:
            conn.rollback()
            print(f"{src['code']}: ошибка, откат")
            raise
        finally:
            conn.close()


if __name__ == "__main__":
    main()