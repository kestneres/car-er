import re
import unicodedata

CYR2LAT = {
    "А": "A", "Б": "B", "В": "V", "Г": "G", "Д": "D", "Е": "E", "Ё": "E",
    "Ж": "ZH", "З": "Z", "И": "I", "Й": "Y", "К": "K", "Л": "L", "М": "M",
    "Н": "N", "О": "O", "П": "P", "Р": "R", "С": "S", "Т": "T", "У": "U",
    "Ф": "F", "Х": "KH", "Ц": "TS", "Ч": "CH", "Ш": "SH", "Щ": "SCH",
    "Ъ": "", "Ы": "Y", "Ь": "", "Э": "E", "Ю": "YU", "Я": "YA",
}

MAKE_ALIASES = {
    "VW": "VOLKSWAGEN", "MB": "MERCEDES BENZ", "MERCEDES": "MERCEDES BENZ",
    "VAZ": "LADA", "ВАЗ": "LADA", "ЛАДА": "LADA", "LADA VAZ": "LADA",
    "ХЕНДЭ": "HYUNDAI", "ХЁНДЭ": "HYUNDAI", "ХЕНДАЙ": "HYUNDAI",
    "КИА": "KIA", "ТОЙОТА": "TOYOTA", "ФОЛЬКСВАГЕН": "VOLKSWAGEN",
}

MODEL_ALIASES = {"KLASSE": "CLASS", "KLASS": "CLASS"}


def strip_accents(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def translit(s):
    return "".join(CYR2LAT.get(ch, ch) for ch in s)


def base_clean(s, to_latin=False):
    s = unicodedata.normalize("NFKC", str(s or ""))
    s = s.upper()
    if to_latin:
        s = translit(s)
    else:
        s = s.replace("Ё", "Е")
    s = strip_accents(s)
    s = re.sub(r"['\u2019`]", "", s)
    s = re.sub(r"[-_/\\]", " ", s)
    s = re.sub(r"[^0-9A-ZА-Я ]", " ", s)
    return " ".join(s.split())


def split_make(raw):
    raw = str(raw or "")
    m = re.match(r"^(.*?)\s*\((.*?)\)\s*$", raw)
    return (m.group(1), m.group(2)) if m else (raw, "")


def normalize_make(raw):
    main, _ = split_make(raw)
    key = base_clean(main)
    return MAKE_ALIASES.get(key, key)


def normalize_model(raw, make_norm=""):
    s = base_clean(raw, to_latin=True)
    if make_norm and s.startswith(make_norm + " "):
        s = s[len(make_norm) + 1:]
    s = re.sub(r"\bA MG\b", "AMG", s)
    tokens = [MODEL_ALIASES.get(t, t) for t in s.split()]
    return " ".join(tokens)


def model_key(model_norm, n_tokens=3):
    return " ".join(model_norm.split()[:n_tokens])


def model_compact(model_norm):
    s = re.sub(r"(?<=\d) (?=\d)", "_", model_norm)
    return s.replace(" ", "")

if __name__ == "__main__":

    assert model_compact("GR 86") == model_compact("GR86") == "GR86"
    assert model_compact("9 5") != model_compact("95")
    assert model_compact("3 15") != model_compact("315")
    assert model_compact("X TERRA") == model_compact("XTERRA")
    print("Все тесты normalize.py пройдены успешно")