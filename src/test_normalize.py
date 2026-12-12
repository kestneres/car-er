from normalize import normalize_make, normalize_model, model_key

mb = normalize_make("Mercedes-Benz")
cases = [
    ("make", "Lada (ВАЗ)"), ("make", "Škoda"), ("make", "Хёндэ"),
    ("make", "Land-Rover"), ("make", "VW"),
    ("model", "MERCEDES BENZ A-Klasse AMG"), ("model", "A-Класс AMG"),
    ("model", "A MG GT"), ("model", "911 Carrera 4S"),
]
for kind, raw in cases:
    out = normalize_make(raw) if kind == "make" else normalize_model(raw, mb)
    print(f"{kind:6}{raw!r:35} -> {out!r}")
print("key N=1:", model_key(normalize_model("911 Carrera 4S", ""), 1))