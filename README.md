# AI Lifting Coach

Turns workout notes into progress charts, and counts reps from lifting videos.

I log my workouts in iPhone Notes with lines like `bench 185x8,8,6`. This
project parses that format into a SQLite database, shows progressive overload in
a Streamlit app, and uses MediaPipe Pose to count and time reps from video.
Everything runs locally and uses free tools.

> **About the data:** `data/sample_workouts.txt` is synthetic sample data. It was
> made up to test and demo the project and is not a real training log.

## Screenshots

<!-- Replace each line with an image, e.g. ![Targets](docs/targets.png) -->

- _Screenshot: next session targets_
- _Screenshot: estimated 1RM chart_
- _Screenshot: lift video analysis_

## Features

**Workout log**
- Parses several note styles, such as `145x8,8,7`, `40 x 12 12 10` and `bw x11,9,8`
- Handles exercise aliases and typos (`bnech` becomes `bench`)
- Estimated 1RM with the Epley formula: `weight * (1 + reps / 30)`
- Personal records, 1RM over time, and sets per week
- Flags a lift as stalled when the last 3 sessions bring no new best estimated 1RM
- Suggests next session targets: add 5 lb, or deload 10% if stalled

**Lift video analysis**
- Upload a `.mov` or `.mp4` and pick the lift
- Counts reps, times each one, and compares the last rep with the first
- Gives a rough depth estimate for squats
- Saves an annotated video with the tracked joints and a running rep count
- Lifts: squat, leg press, bench, incline db, dips, barbell row, lat pulldown,
  pullups, curls, ohp, tricep pushdown, deadlift, rdl

## How it works

```
workout notes --> parser.py --> db.py --------+
                                              v
                                        SQLite (lifts.db) --> stats.py --> Streamlit (app.py)
                                              ^
lift video --> MediaPipe Pose --> rep counting --> video_db.py
               (video_analysis.py)     |
                                       +--> results and annotated video --> Streamlit (app.py)
```

**Rep counting:** MediaPipe finds the body joints in every frame. Most lifts are
tracked by the angle at one joint, such as the elbow for bench. Squats use hip
height minus knee height, which mostly cancels out camera movement. A rep is
counted when that value crosses a midpoint line and comes back.

| File | What it does |
|---|---|
| `parser.py` | Reads the notes and turns each line into structured data |
| `db.py` | Loads the parsed lifts into SQLite |
| `stats.py` | 1RM, PRs, weekly sets, plateaus and targets |
| `video_analysis.py` | Pose tracking, rep counting and the annotated video |
| `video_db.py` | Saves video results to SQLite |
| `app.py` | The Streamlit app |
| `check_pose.py` | Quick check of pose tracking on one video frame |

## Setup

Needs Python 3.12.

```bash
git clone https://github.com/sahilkamadana/ai-lifting-coach.git
cd ai-lifting-coach
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Download the MediaPipe pose model, which is not stored in this repo:

```bash
mkdir -p models
curl -L -o models/pose_landmarker_full.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task
```

## Run it

Run these from the project folder. Load the workouts first, because the app needs
the database:

```bash
python db.py
streamlit run app.py
```

To analyze a video without the app:

```bash
python video_analysis.py videos/bench1.mov bench
```

## Accuracy

| What | Result |
|---|---|
| Parser accuracy | TBD |
| Rep-count accuracy | TBD |

## Known limitations

**Workout log**
- The year is set to 2026 in `parser.py`, because the notes only have month and day.
- The parser always reads `data/sample_workouts.txt`, and lines it can't read are
  skipped and printed as `MISSED`.
- `python db.py` replaces all saved workout sets each time it runs.
- Lifts with 3 or fewer sessions can't be flagged as stalled.
- Targets round to the nearest 5 lb, which is a big change on light lifts.

**Video**
- Curls, tricep pushdown, dips, leg press and RDL have not been tested on real
  video. Calf raises are not supported.
- Follows one person, and needs the working arm or leg in view.
- Clips that start or end mid-rep can be miscounted.
- Depth and slowdown are rough estimates. Depth depends on the camera angle.
- Analyzing the same video twice saves two results.
- Only run on macOS so far.
