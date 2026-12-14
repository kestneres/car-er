from collections import Counter

import psycopg2
from psycopg2.extras import execute_values

import normalize as N

DB = dict(host="localhost", port=5432, dbname="car_er", user="postgres")


def make_norm_fn(name):
    fn = (getattr(N, "normalize_make", None)
          or getattr(N, "normalize_brand", None)
          or N.base_clean)
    return fn(name)


def model_norm_fn(name, make_norm):
    return N.normalize_model(name, make_norm)


def model_compact_fn(model_norm):
    return N.model_compact(model_norm)
# -----------------------------------------------------------------

SQL_RAW = """
SELECT record_id, source_code, record_type, parent_key, record_key,
       payload->>'name' AS name,
       COALESCE(payload->>'year_from', payload->>'yearStart') AS y1,
       COALESCE(payload->>'year_to',   payload->>'yearEnd')   AS y2,
       payload->>'id' AS payload_id
FROM raw.source_record
ORDER BY record_id
"""


def to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def main():
    conn = psycopg2.connect(**DB)
    try:
        cur = conn.cursor()
        cur.execute(SQL_RAW)
        rows = cur.fetchall()

        make_rows, make_lookup = [], {}
        for (rid, src, rtype, parent, key, name,
             y1, y2, payload_id) in rows:
            if rtype != "make" or not name or not name.strip():
                continue
            mn = make_norm_fn(name)
            if not mn:
                continue
            make_id = payload_id if src != "gor3a" else key
            make_rows.append((rid, src, make_id, name, mn,
                              to_int(y1), to_int(y2)))
            make_lookup.setdefault((src, key), mn)

        model_rows, skipped = [], Counter()
        for (rid, src, rtype, parent, key, name,
             y1, y2, payload_id) in rows:
            if rtype != "model":
                continue
            mk = make_lookup.get((src, parent))
            if mk is None or not name or not name.strip():
                skipped[src] += 1
                continue
            mdn = model_norm_fn(name, mk)
            if not mdn:
                skipped[src] += 1
                continue
            model_rows.append((rid, src, parent, mk, name, mdn,
                               model_compact_fn(mdn),
                               to_int(y1), to_int(y2)))

        cur.execute("TRUNCATE clean.model, clean.make RESTART IDENTITY")
        execute_values(
            cur,
            """INSERT INTO clean.make
               (raw_record_id, source_code, source_make_id, make_raw,
                make_norm, year_from, year_to) VALUES %s""",
            make_rows, page_size=1000)
        execute_values(
            cur,
            """INSERT INTO clean.model
               (raw_record_id, source_code, source_make_id, make_norm,
                model_raw, model_norm, model_compact, year_from, year_to)
               VALUES %s""",
            model_rows, page_size=1000)
        conn.commit()

        print("марок:", len(make_rows), "моделей:", len(model_rows))
        print("пропущено моделей (нет марки или пустое имя):", dict(skipped))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()