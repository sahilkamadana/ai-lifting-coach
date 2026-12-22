"""Measure how many workout-note lines parser.py reads correctly.

The notes below are made up. They are not in data/sample_workouts.txt.
A line only counts as correct if every field is right: exercise, weight,
bodyweight and reps (or the date). Lines marked None are comments that the
parser should skip.

Run from the project folder: python tests/check_parser.py
"""
import contextlib
import io
import os
import runpy
import tempfile
from pathlib import Path

PARSER = Path(__file__).resolve().parent.parent / "parser.py"

# (line, (exercise, weight, bodyweight, reps)), or a list if one line has several
SAME_STYLE = [  # same styles as the sample notes, new numbers
    ("bench 165x6,6,5", ("bench", 165, False, [6, 6, 5])),
    ("ohp 80x8,8,7", ("ohp", 80, False, [8, 8, 7])),
    ("squat 210x5x3", ("squat", 210, False, [5, 5, 5])),
    ("incline db 50s x8,8,6", ("incline db", 50, False, [8, 8, 6])),
    ("tricep pushdown 55 x 12 10 9", ("tricep pushdown", 55, False, [12, 10, 9])),
    ("leg press 320 x 10, 10, 8", ("leg press", 320, False, [10, 10, 8])),
    ("sq 215 5/5/4", ("squat", 215, False, [5, 5, 4])),
    ("bench 160lbs x 8,7,6", ("bench", 160, False, [8, 7, 6])),
    ("pull ups bw x12,11,9", ("pullups", 0, True, [12, 11, 9])),
    ("pullups bw+15 x6,6,5", ("pullups", 15, True, [6, 6, 5])),
    ("dl 270x3", ("deadlift", 270, False, [3])),
    ("Bench Press 170 x 5, 5, 5", ("bench", 170, False, [5, 5, 5])),
    ("ohp 95x4,3,3 grindy", ("ohp", 95, False, [4, 3, 3])),
    ("bnech 155x10,9,8", ("bench", 155, False, [10, 9, 8])),
    ("calf raises 160x15,14,12", ("calf raises", 160, False, [15, 14, 12])),
    ("lat pulldown 120 x 10 10 9", ("lat pulldown", 120, False, [10, 10, 9])),
]

VARIATIONS = [  # small variations someone could easily type
    ("Squats 205x5,5,5", ("squat", 205, False, [5, 5, 5])),
    ("RDL 175x10,9", ("rdl", 175, False, [10, 9])),
    ("bench 165 X 6,6,6", ("bench", 165, False, [6, 6, 6])),
    ("bench: 165x6,6,6", ("bench", 165, False, [6, 6, 6])),
    ("bench 167.5x5,5,4", ("bench", 167.5, False, [5, 5, 4])),
    ("curls 27.5 x 10,9,8", ("curls", 27.5, False, [10, 9, 8])),
    ("Pull-ups bw x10,9,8", ("pullups", 0, True, [10, 9, 8])),
    ("dips BW x12,11,10", ("dips", 0, True, [12, 11, 10])),
    ("dips bw + 25 x8,7,6", ("dips", 25, True, [8, 7, 6])),
    ("bench 135x10, 155x8, 165x6", [
        ("bench", 135, False, [10]), ("bench", 155, False, [8]), ("bench", 165, False, [6])]),
    ("squat 3x5 @ 205", ("squat", 205, False, [5, 5, 5])),
    ("rows 125x10,10,9", ("barbell row", 125, False, [10, 10, 9])),
    ("overhead press 85x6,6,6", ("ohp", 85, False, [6, 6, 6])),
    ("deadlifts 265x5", ("deadlift", 265, False, [5])),
    ("curls 30x12,10,10 (last one ugly)", ("curls", 30, False, [12, 10, 10])),
    ("ohp 90x5,5,5 PR!!", ("ohp", 90, False, [5, 5, 5])),
]

COMMENTS = [  # not lifts, so the parser should skip them
    ("felt tired today", None),
    ("slept 5 hours", None),
    ("bodyweight 172 this morning", None),
    ("rest 2 min between sets", None),
]

# (date line, date the parser should store)
DATES = [
    ("12/12 push", "2026-12-12"),
    ("Dec 14 - legs", "2026-12-14"),
    ("12-16 pull", "2026-12-16"),
    ("December 18 push", "2026-12-18"),
    ("12/20/26 legs", "2026-12-20"),
    ("Mon 12/21 pull", "2026-12-21"),
]


def run_parser(notes):
    """Run parser.py on some notes in a temporary folder and return its lifts."""
    home = os.getcwd()
    with tempfile.TemporaryDirectory() as folder:
        os.mkdir(os.path.join(folder, "data"))
        Path(folder, "data", "sample_workouts.txt").write_text(notes)
        os.chdir(folder)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                return runpy.run_path(str(PARSER))["lifts"]
        except IndexError:  # parser.py prints lifts[0], which fails when nothing parsed
            return []
        except Exception as error:
            return repr(error)
        finally:
            os.chdir(home)


def check(line, want):
    # bench 100x5 comes first so parser.py always has one lift to print
    got = run_parser(f"1/5 push\nbench 100x5\n{line}\n")
    if isinstance(got, str):
        return False, got
    got = [(g["exercise"], g["weight"], g["bodyweight"], g["reps"]) for g in got[1:]]
    if want is None:
        want = []
    elif isinstance(want, tuple):
        want = [want]
    return got == want, got


def main():
    scores = []
    for name, lines in [("usual styles", SAME_STYLE), ("variations", VARIATIONS),
                        ("comments", COMMENTS)]:
        right = 0
        for line, want in lines:
            ok, got = check(line, want)
            right += ok
            if not ok:
                print(f"WRONG {line!r} -> {got}")
        scores.append(f"{name}: {right} of {len(lines)}")
    dates_right = 0
    for line, want in DATES:
        got = run_parser(f"{line}\nbench 100x5\n")
        ok = isinstance(got, list) and [g["date"] for g in got] == [want]
        dates_right += ok
        if not ok:
            print(f"WRONG date {line!r} -> {got}")
    scores.append(f"dates: {dates_right} of {len(DATES)}")
    print("\n".join(scores))


if __name__ == "__main__":
    main()
