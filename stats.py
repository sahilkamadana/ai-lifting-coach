import sqlite3
from datetime import date


def epley(weight, reps):
    if reps == 1:
        return weight
    return weight * (1 + reps / 30)


def get_prs():
    conn = sqlite3.connect("lifts.db")
    rows = conn.execute(
        "SELECT exercise, weight, reps FROM sets WHERE bodyweight = 0"
    ).fetchall()
    conn.close()

    best = {}
    for exercise, weight, reps in rows:
        e1rm = epley(weight, reps)
        if exercise not in best or e1rm > best[exercise]:
            best[exercise] = e1rm
    return best


def weekly_sets():
    conn = sqlite3.connect("lifts.db")
    rows = conn.execute("SELECT date FROM sets").fetchall()
    conn.close()

    counts = {}
    for (d,) in rows:
        week = date.fromisoformat(d).isocalendar().week
        counts[week] = counts.get(week, 0) + 1
    return counts


for exercise, e1rm in get_prs().items():
    print(exercise, round(e1rm))

print(weekly_sets())