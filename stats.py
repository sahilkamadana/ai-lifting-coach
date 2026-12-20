import sqlite3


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

for exercise, e1rm in get_prs().items():
    print(exercise, round(e1rm))