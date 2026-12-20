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


def e1rm_history(exercise):
    conn = sqlite3.connect("lifts.db")
    rows = conn.execute(
        "SELECT date, weight, reps FROM sets WHERE exercise = ? AND bodyweight = 0",
        (exercise,),
    ).fetchall()
    conn.close()

    best = {}
    for d, weight, reps in rows:
        e1rm = epley(weight, reps)
        if d not in best or e1rm > best[d]:
            best[d] = e1rm
    return best