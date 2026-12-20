import sqlite3
from parser import lifts

conn = sqlite3.connect("lifts.db")

conn.execute("""
    CREATE TABLE IF NOT EXISTS sets (
        id INTEGER PRIMARY KEY,
        date TEXT,
        exercise TEXT,
        weight INTEGER,
        bodyweight INTEGER,
        set_number INTEGER,
        reps INTEGER
    )
""")

conn.execute("DELETE FROM sets")

for lift in lifts:
    for i, reps in enumerate(lift["reps"], start=1):
        conn.execute(
            "INSERT INTO sets (date, exercise, weight, bodyweight, set_number, reps) VALUES (?, ?, ?, ?, ?, ?)",
            (lift["date"], lift["exercise"], lift["weight"], lift["bodyweight"], i, reps),
        )

conn.commit()
count = conn.execute("SELECT COUNT(*) FROM sets").fetchone()[0]
print(count, "sets saved")
conn.close()