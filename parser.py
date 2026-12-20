import re

MONTHS = r"^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)"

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


def to_reps(text):
    parts = re.split(r"[,/ ]+", text.strip())
    return [int(p) for p in parts if p]


def to_weight(text):
    if text.startswith("bw"):
        extra = text[3:]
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
            current_date = line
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
for lift in lifts[:8]:
    print(lift)