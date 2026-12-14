import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data" / "gold" / "pairs_to_label.csv"
DB = dict(host="localhost", port=5432, dbname="car_er", user="postgres")
PRIORITY = {"cars_base": 0, "carhub": 1, "gor3a": 2}


def read_manual():
    with open(GOLD, encoding="utf-8-sig", newline="") as f:
        sample = f.read(2048)
        f.seek(0)
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        rows = [
            r for r in csv.DictReader(f, dialect=dialect)
            if r["method"] == "prefix" and (r["label"] or "").strip() in ("0", "1")
        ]
    uniq = {}
    for r in rows:
        a, b = sorted([r["model_a"], r["model_b"]])
        uniq[(r["make_norm"], a, b)] = int(r["label"].strip())
    extra = ROOT / "data" / "gold" / "manual_extra.csv"
    if extra.exists():
        with open(extra, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                a, b = sorted([r["model_a"], r["model_b"]])
                uniq[(r["make_norm"], a, b)] = int(r["label"])
    return uniq


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def main():
    manual = read_manual()
    conn = psycopg2.connect(**DB)
    try:
        cur = conn.cursor()
        cur.execute("""SELECT clean_model_id, source_code, make_norm, model_norm,
                              model_compact, year_from, year_to
                       FROM clean.model ORDER BY clean_model_id""")
        items = cur.fetchall()

        cur.execute(
            "SELECT alias_norm, canonical_norm "
            "FROM master.make_alias WHERE relation = 'alias'"
        )
        alias = dict(cur.fetchall())
        items = [(i[0], i[1], alias.get(i[2], i[2])) + tuple(i[3:]) for i in items]

        cur.execute("SELECT make_norm, make_raw FROM clean.make")
        names = defaultdict(Counter)
        for mk, raw in cur.fetchall():
            names[alias.get(mk, mk)][raw] += 1

        dsu = DSU(len(items))
        by_compact, by_norm = {}, defaultdict(list)
        for i, (_, _, mk, norm, comp, _, _) in enumerate(items):
            if (mk, comp) in by_compact:
                dsu.union(by_compact[(mk, comp)], i)
            else:
                by_compact[(mk, comp)] = i
            by_norm[(mk, norm)].append(i)

        manual_roots_pairs = []
        skipped = []
        for (mk, a, b), label in manual.items():
            if label != 1:
                continue
            if not by_norm.get((mk, a)) or not by_norm.get((mk, b)):
                skipped.append((mk, a, b))
                continue
            dsu.union(by_norm[(mk, a)][0], by_norm[(mk, b)][0])
            manual_roots_pairs.append(by_norm[(mk, a)][0])
        print("пар с меткой 1 без записи в clean:", skipped)

        groups = defaultdict(list)
        for i in range(len(items)):
            groups[dsu.find(i)].append(i)
        manual_roots = {dsu.find(i) for i in manual_roots_pairs}

        cur.execute("""TRUNCATE master.model_source, master.model,
                       master.make, master.manual_pair RESTART IDENTITY""")
        execute_values(
            cur,
            "INSERT INTO master.manual_pair (make_norm, model_a, model_b, label) VALUES %s",
            [(mk, a, b, lab) for (mk, a, b), lab in manual.items()],
        )

        makes = sorted({it[2] for it in items})
        make_res = execute_values(
            cur,
            "INSERT INTO master.make (make_norm, make_name) VALUES %s "
            "RETURNING make_norm, master_make_id",
            [(mk, names[mk].most_common(1)[0][0] if names[mk] else mk) for mk in makes],
            fetch=True,
        )
        make_id = dict(make_res)

        model_rows, order = [], []
        for root, idxs in groups.items():
            members = [items[i] for i in idxs]
            counts = Counter(m[3] for m in members)

            def rank(kv):
                name, cnt = kv
                prio = min(PRIORITY[m[1]] for m in members if m[3] == name)
                return (-cnt, name.isdigit(), prio, len(name), name)

            best = sorted(counts.items(), key=rank)[0][0]
            mk = members[0][2]
            years1 = [m[5] for m in members if m[5] is not None]
            years2 = [m[6] for m in members if m[6] is not None]
            is_placeholder = bool(re.fullmatch(
                r"SERIES [0-9]+|N A|NA|OTHERS?|UNKNOWN|TBD|NONE|NO NAME", best
            ))
            model_rows.append((
                make_id[mk],
                best,
                members[0][4],
                len({m[1] for m in members}),
                min(years1) if years1 else None,
                max(years2) if years2 else None,
                is_placeholder,
            ))
            order.append(root)

        res = execute_values(
            cur,
            """INSERT INTO master.model
               (master_make_id, model_name, model_compact, n_sources,
                year_from, year_to, is_placeholder)
               VALUES %s RETURNING master_model_id""",
            model_rows,
            fetch=True,
        )
        ids = [r[0] for r in res]

        links, methods = [], Counter()
        for root, mid in zip(order, ids):
            idxs = groups[root]
            norms = {items[i][3] for i in idxs}
            if root in manual_roots:
                method = "manual"
            elif len(norms) > 1:
                method = "compact"
            else:
                method = "exact"
            methods[method] += len(idxs)
            for i in idxs:
                links.append((items[i][0], mid, method))

        execute_values(
            cur,
            "INSERT INTO master.model_source "
            "(clean_model_id, master_model_id, match_method) VALUES %s",
            links,
            page_size=2000,
        )
        conn.commit()

        print("марок:", len(makes), "моделей в master:", len(model_rows))
        print("clean-записей:", len(items), "связей:", len(links))
        print("по методу:", dict(methods))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()