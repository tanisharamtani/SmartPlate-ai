import re

# Valid Indian state / UT codes
STATE_CODES = {
    "AN", "AP", "AR", "AS", "BR", "CG", "CH", "DD", "DL", "DN", "GA", "GJ",
    "HP", "HR", "JH", "JK", "KA", "KL", "LA", "LD", "MH", "ML", "MN", "MP",
    "MZ", "NL", "OD", "OR", "PB", "PY", "RJ", "SK", "TN", "TR", "TS", "UK",
    "UP", "WB",
}

# Letters that look like digits, and digits that look like letters
TO_DIGIT = {"O": "0", "Q": "0", "D": "0", "I": "1", "L": "1", "Z": "2",
            "A": "4", "S": "5", "G": "6", "T": "7", "B": "8"}
TO_LETTER = {"0": "O", "1": "I", "2": "Z", "4": "A", "5": "S",
             "6": "G", "7": "T", "8": "B"}

# Letters OCR often mixes up in the state code
LOOKALIKE = {"N": ["M", "H"], "M": ["N", "H"], "H": ["M", "N"],
             "D": ["O"], "O": ["D"], "U": ["V"], "V": ["U"]}


def fix_state(code):
    """If the state code isn't real, try swapping look-alike letters."""
    if code in STATE_CODES:
        return code
    for i in range(2):
        for alt in LOOKALIKE.get(code[i], []):
            attempt = code[:i] + alt + code[i + 1:]
            if attempt in STATE_CODES:
                return attempt
    return code


def clean_plate(raw):
    text = re.sub(r"[^A-Z0-9]", "", raw.upper())

    if len(text) == 10:
        template = "LLDDLLDDDD"
    elif len(text) == 9:
        template = "LLDDLDDDD"
    else:
        return {"plate": text, "valid": False, "note": "unexpected length"}

    fixed = ""
    for ch, kind in zip(text, template):
        if kind == "D":
            fixed += TO_DIGIT.get(ch, ch)
        else:
            fixed += TO_LETTER.get(ch, ch)

    fixed = fix_state(fixed[:2]) + fixed[2:]
    valid = bool(re.fullmatch(r"[A-Z]{2}[0-9]{2}[A-Z]{1,3}[0-9]{4}", fixed)) \
        and fixed[:2] in STATE_CODES
    return {"plate": fixed, "valid": valid, "note": ""}


if __name__ == "__main__":
    for sample in ["NHGZBP8265", "HHGZBP8265", "MH47BP8265"]:
        print(sample, "->", clean_plate(sample))