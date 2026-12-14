import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data" / "gold" / "pairs_to_label.csv"

with open(PATH, encoding="utf-8-sig", newline="") as f:
    dialect = csv.Sniffer().sniff(f.read(2048), delimiters=",;\t")
    f.seek(0)
    rows = [r for r in csv.DictReader(f, dialect=dialect) if r["method"] == "prefix"]

uniq = {}
for r in rows:
    key = (r["make_norm"], frozenset([r["model_a"], r["model_b"]]))
    uniq[key] = (r["label"] or "").strip()

n = len(uniq)
good = sum(1 for v in uniq.values() if v == "1")
print(f"prefix без дублей: {n} пар, верных {good}, precision {good / n:.3f}")

by_make = defaultdict(lambda: [0, 0])
for (mk, _), lab in uniq.items():
    by_make[mk][0] += 1
    by_make[mk][1] += lab == "1"

print("\nМарки с ложными парами:")
for mk, (t, g) in sorted(by_make.items(), key=lambda x: x[1][0] - x[1][1], reverse=True):
    if t > g:
        print(f"  {mk}: {g}/{t}")

safe = [(mk, t) for mk, (t, g) in by_make.items() if g == t and t >= 3]
print("\nМарки без ошибок и не менее 3 пар:", len(safe))
print(sorted(safe, key=lambda x: -x[1]))