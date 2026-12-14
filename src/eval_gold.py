import csv
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data" / "gold" / "pairs_to_label.csv"
OUT = ROOT / "data" / "gold" / "eval_summary.csv"


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - m) / d, (c + m) / d


def method_group(m):
    return "trgm>=0.5" if m.startswith("trgm") else m


with open(PATH, encoding="utf-8-sig", newline="") as f:
    sample = f.read(2048)
    f.seek(0)
    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    rows = list(csv.DictReader(f, dialect=dialect))

stats = defaultdict(lambda: {"1": 0, "0": 0, "?": 0, "": 0})
wrong = defaultdict(list)
for r in rows:
    g = method_group(r["method"])
    lab = (r["label"] or "").strip()
    if lab not in ("1", "0", "?"):
        lab = ""
    stats[g][lab] += 1
    if lab == "0":
        wrong[g].append((r["make_norm"], r["model_a"], r["model_b"]))

out_rows = []
print(f"{'метод':<14}{'размечено':>10}{'верно':>7}{'ложно':>7}{'?':>4}{'пусто':>7}{'precision':>11}   95% ДИ")
for g, s in stats.items():
    n = s["1"] + s["0"]
    prec = s["1"] / n if n else float("nan")
    lo, hi = wilson(s["1"], n)
    print(f"{g:<14}{n:>10}{s['1']:>7}{s['0']:>7}{s['?']:>4}{s['']:>7}{prec:>11.3f}   {lo:.3f}-{hi:.3f}")
    out_rows.append([g, n, s["1"], s["0"], s["?"], s[""], round(prec, 4), round(lo, 4), round(hi, 4)])

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["method", "labeled", "true", "false", "disputed", "empty",
                "precision", "ci_low", "ci_high"])
    w.writerows(out_rows)

for g in ("exact", "compact_only", "prefix"):
    if wrong.get(g):
        print(f"\nЛожные пары: {g} ({len(wrong[g])})")
        for mk, a, b in wrong[g][:40]:
            print(f"  {mk}: {a}  |  {b}")