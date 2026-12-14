import csv
import random
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "gold" / "pairs_to_label.csv"
OUT.parent.mkdir(parents=True, exist_ok=True)

DB = dict(host="localhost", port=5432, dbname="car_er", user="postgres")
PAIRS = [("carhub", "cars_base"), ("carhub", "gor3a"), ("cars_base", "gor3a")]
random.seed(42)

# разобранные вручную триграммные кандидаты (carhub, cars_base)
TRGM_FALSE = {("QIN", "QIN L"), ("A6L E TRON", "A2 E TRON"),
              ("Q2L E TRON", "A2 E TRON"), ("Q6L E TRON", "A2 E TRON"),
              ("TIGUAN X", "ID TIGUAN"), ("TIGUAN L", "ID TIGUAN")}
TRGM_DISPUTED = {("105 120", "105 120 125 130"),
                 ("TRAVELLER 7 C DM", "TRAVELER 7"),
                 ("PREFACE L90", "PREFACE PLUS")}


def load():
    conn = psycopg2.connect(**DB)
    cur = conn.cursor()
    cur.execute("""SELECT DISTINCT source_code, make_norm, model_norm, model_compact
                   FROM clean.model""")
    data = {}
    for src, mk, norm, comp in cur.fetchall():
        data.setdefault(src, {}).setdefault(mk, []).append((norm, comp))
    cur.execute("""
        SELECT DISTINCT a.make_norm, a.model_norm, b.model_norm,
               round(similarity(a.model_norm, b.model_norm)::numeric, 2)
        FROM clean.model a JOIN clean.model b
          ON a.make_norm = b.make_norm
        WHERE a.source_code = 'carhub' AND b.source_code = 'cars_base'
          AND a.model_compact <> b.model_compact
          AND similarity(a.model_norm, b.model_norm) >= 0.5""")
    trgm = cur.fetchall()
    conn.close()
    return data, trgm


def main():
    data, trgm = load()
    exact, compact_only, prefix = [], [], []

    for s1, s2 in PAIRS:
        for mk in set(data[s1]) & set(data[s2]):
            r1, r2 = data[s1][mk], data[s2][mk]
            n1, n2 = {n for n, _ in r1}, {n for n, _ in r2}
            c1, c2 = {c for _, c in r1}, {c for _, c in r2}
            for n in n1 & n2:
                exact.append((s1, s2, mk, n, n, "exact", ""))
            for c in c1 & c2:
                a = sorted(n for n, cc in r1 if cc == c)
                b = sorted(n for n, cc in r2 if cc == c)
                if not set(a) & set(b):
                    for x in a:
                        for y in b:
                            compact_only.append((s1, s2, mk, x, y, "compact_only", "1"))
            ua = [n for n, c in r1 if c not in c2]
            ub = [n for n, c in r2 if c not in c1]
            for x in ua:
                for y in ub:
                    lx, ly = x.split(), y.split()
                    if (len(lx) == len(ly) + 1 and x.endswith(" " + y)) or \
                       (len(ly) == len(lx) + 1 and y.endswith(" " + x)):
                        prefix.append((s1, s2, mk, x, y, "prefix", ""))

    exact_sample = random.sample(exact, min(40, len(exact)))
    trgm_rows = []
    for mk, a, b, sim in trgm:
        label = "0" if (a, b) in TRGM_FALSE else "?" if (a, b) in TRGM_DISPUTED else "1"
        trgm_rows.append(("carhub", "cars_base", mk, a, b, f"trgm_{sim}", label))

    rows = exact_sample + compact_only + prefix + trgm_rows
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source_a", "source_b", "make_norm", "model_a",
                    "model_b", "method", "label"])
        w.writerows(rows)

    print("exact всего:", len(exact), "-> в выборке:", len(exact_sample))
    print("compact_only:", len(compact_only))
    print("prefix:", len(prefix))
    print("trgm:", len(trgm_rows))
    print("без метки:", sum(1 for r in rows if r[6] == ""))


if __name__ == "__main__":
    main()