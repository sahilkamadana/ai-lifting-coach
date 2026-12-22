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
        iso = date.fromisoformat(d).isocalendar()
        key = (iso.year, iso.week)  # the year keeps week 2 of 2026 and 2027 apart
        counts[key] = counts.get(key, 0) + 1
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


def get_plateaus(last_n=3):
    stalled = []
    for exercise in get_prs():
        history = e1rm_history(exercise)
        sessions = [history[d] for d in sorted(history)]
        if len(sessions) <= last_n:
            continue
        before = max(sessions[:-last_n])
        recent = max(sessions[-last_n:])
        if recent <= before:
            stalled.append(exercise)
    return stalled


def last_top_set(exercise):
    conn = sqlite3.connect("lifts.db")
    row = conn.execute(
        """SELECT weight, MAX(reps) FROM sets
           WHERE exercise = ? AND bodyweight = 0
             AND date = (SELECT MAX(date) FROM sets WHERE exercise = ? AND bodyweight = 0)
           GROUP BY weight ORDER BY weight DESC LIMIT 1""",
        (exercise, exercise),
    ).fetchone()
    conn.close()
    return row


def get_targets():
    stalled = get_plateaus()
    targets = {}
    for exercise in get_prs():
        weight, reps = last_top_set(exercise)
        if exercise in stalled:
            new_weight = round(weight * 0.9 / 5) * 5
            targets[exercise] = (new_weight, reps, "stalled, deload 10%")
        else:
            targets[exercise] = (weight + 5, reps, "add 5 lb")
    return targets


if __name__ == "__main__":
    print("stalled:", get_plateaus())
    for exercise, (w, r, note) in get_targets().items():
        print(exercise, w, "x", r, "-", note)