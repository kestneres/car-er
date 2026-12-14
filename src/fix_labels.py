import csv
from pathlib import Path

path = Path("data/gold/pairs_to_label.csv")
fix = {("AUDI", "100 200", "200"), ("ROEWE", "7", "JIAYUE 07")}

with open(path, encoding="utf-8-sig", newline="") as f:
    sample = f.read(2048)
    f.seek(0)
    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    reader = csv.DictReader(f, dialect=dialect)
    cols = reader.fieldnames
    rows = list(reader)

changed = 0
for r in rows:
    a, b = sorted([r["model_a"], r["model_b"]])
    if (r["make_norm"], a, b) in {(m, *sorted([x, y])) for m, x, y in fix}:
        r["label"] = "0"
        changed += 1

with open(path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, dialect=dialect)
    w.writeheader()
    w.writerows(rows)

print("изменено строк:", changed)