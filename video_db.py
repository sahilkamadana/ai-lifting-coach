import sqlite3
from datetime import datetime


def save_video_result(video, rep_times, depth_hits, slowdown, lift="squat"):
    conn = sqlite3.connect("lifts.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS video_sets (
            id INTEGER PRIMARY KEY,
            video TEXT,
            analyzed_at TEXT,
            reps INTEGER,
            avg_rep_seconds REAL,
            slowdown_pct REAL,
            depth_hits INTEGER,
            lift TEXT DEFAULT 'squat'
        )
    """)
    # Databases made before other lifts were supported have no lift column
    columns = [row[1] for row in conn.execute("PRAGMA table_info(video_sets)")]
    if "lift" not in columns:
        conn.execute("ALTER TABLE video_sets ADD COLUMN lift TEXT DEFAULT 'squat'")
    avg = sum(rep_times) / len(rep_times) if rep_times else 0
    conn.execute(
        "INSERT INTO video_sets (video, analyzed_at, reps, avg_rep_seconds, slowdown_pct, depth_hits, lift) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (video, datetime.now().isoformat(timespec="seconds"),
         len(rep_times), avg, slowdown, depth_hits, lift),
    )
    conn.commit()
    conn.close()