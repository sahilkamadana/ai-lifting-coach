import sqlite3
from datetime import datetime


def save_video_result(video, rep_times, depth_hits, slowdown):
    conn = sqlite3.connect("lifts.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS video_sets (
            id INTEGER PRIMARY KEY,
            video TEXT,
            analyzed_at TEXT,
            reps INTEGER,
            avg_rep_seconds REAL,
            slowdown_pct REAL,
            depth_hits INTEGER
        )
    """)
    avg = sum(rep_times) / len(rep_times) if rep_times else 0
    conn.execute(
        "INSERT INTO video_sets (video, analyzed_at, reps, avg_rep_seconds, slowdown_pct, depth_hits) VALUES (?, ?, ?, ?, ?, ?)",
        (video, datetime.now().isoformat(timespec="seconds"),
         len(rep_times), avg, slowdown, depth_hits),
    )
    conn.commit()
    conn.close()