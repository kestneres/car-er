import glob
import json

import pandas as pd

with open(sorted(glob.glob("data/raw/cars_base_2*[0-9].json"))[-1], encoding="utf-8") as f:
    brands = json.load(f)["data"]

cb_marks = {b["id"].upper() for b in brands}
cb_models = {m["id"].upper() for b in brands for m in b["models"]}

df = pd.read_csv("data/raw/chinese_cars_catalog.csv")
print("Столбцы:", list(df.columns))

marks = set(df["mark_id"].astype(str).str.upper())
models = set(df["model_id"].astype(str).str.upper())

print("Марок в датасете:", len(marks), "| есть в cars-base по id:", len(marks & cb_marks))
print("Моделей в датасете:", len(models), "| есть в cars-base по id:", len(models & cb_models))
print("Модели, которых нет в cars-base (первые 15):", sorted(models - cb_models)[:15])