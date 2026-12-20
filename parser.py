import re

MONTHS = r"^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)"

with open("data/sample_workouts.txt") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        if re.match(r"^\d", line) or re.match(MONTHS, line, re.IGNORECASE):
            print("DATE:", line)
            continue
        s = re.search(r"(\d+)\s*x\s*(\d+)\s*x\s*(\d+)", line)
        if s:
            reps = [int(s.group(2))] * int(s.group(3))
            print("LIFT:", s.group(1), reps, "|", line)
            continue
        m = re.search(r"(bw\+?\d*|\d+)[a-z]*\s*x?\s*([\d,/ ]+)", line)
        if m:
            print("LIFT:", m.group(1), m.group(2), "|", line)
        else:
            print("MISSED:", line)