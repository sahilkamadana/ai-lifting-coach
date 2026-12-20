import re
from datetime import date

MONTHS = r"^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)"

MONTH_NUMS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
              "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}

YEAR = 2026

ALIASES = {
    "bnech": "bench",
    "bench press": "bench",
    "sq": "squat",
    "squats": "squat",
    "dl": "deadlift",
    "pull ups": "pullups",
    "pushdowns": "tricep pushdown",
    "row": "barbell row",
}


def to_date(text):
    m = re.match(r"(\d+)[/-](\d+)", text)
    if m:
        return date(YEAR, int(m.group(1)), int(m.group(2)))
    m = re.match(r"([a-z]+)\s+(\d+)", text, re.IGNORECASE)
    if m:
        month = MONTH_NUMS[m.group(1).lower()[:3]]
        return date(YEAR, month, int(m.group(2)))
    return None


def to_reps(text):
    parts = re.split(r"[,/ ]+", text.strip())
    return [int(p) for p in parts if p]


def to_weight(text):
    if text.startswith("bw"):
        extra = text[2:].lstrip("+")
        return (int(extra) if extra else 0), True
    return int(text), False


current_date = None
lifts = []

with open("data/sample_workouts.txt") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        if re.match(r"^\d", line) or re.match(MONTHS, line, re.IGNORECASE):
            current_date = str(to_date(line))
            continue
        s = re.search(r"(\d+)\s*x\s*(\d+)\s*x\s*(\d+)", line)
        if s:
            name = line[:s.start()].strip().lower()
            name = ALIASES.get(name, name)
            reps = [int(s.group(2))] * int(s.group(3))
            lifts.append({"date": current_date, "exercise": name,
                          "weight": int(s.group(1)), "bodyweight": False,
                          "reps": reps})
            continue
        m = re.search(r"(bw\+?\d*|\d+)[a-z]*\s*x?\s*([\d,/ ]+)", line)
        if m:
            name = line[:m.start()].strip().lower()
            name = ALIASES.get(name, name)
            weight, bw = to_weight(m.group(1))
            lifts.append({"date": current_date, "exercise": name,
                          "weight": weight, "bodyweight": bw,
                          "reps": to_reps(m.group(2))})
        else:
            print("MISSED:", line)

print(len(lifts), "lifts parsed")
print(lifts[0])