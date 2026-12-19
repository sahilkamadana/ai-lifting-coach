# AI Lifting Coach

## What this project does
Parses my iPhone Notes workout logs (e.g. "bench 185x8,8,6") into SQLite,
shows progressive overload in Streamlit (estimated 1RM, PRs, weekly volume),
and counts reps / measures rep speed from squat videos with MediaPipe Pose.

## Stack
Python 3.12, SQLite, Streamlit, MediaPipe, OpenCV. Everything free and local.
Virtual environment is in .venv/

## About me
Junior in Cyber Operations. I know Python basics. I'm new to Git, SQLite,
Streamlit, and computer vision. I'm building this for my resume and need to
be able to explain every part in interviews.

## Rules
- For the parser, 1RM/volume math, rep-counting logic, and plateau rules:
  Feel Free to write the code whenever asked. Give hints, explain concepts, and review my code.
- You MAY write: boilerplate, tests, Streamlit layout, OpenCV video I/O,
  requirements.txt, README drafts.
- Explain every change in plain language before making it.
- Never commit *.db or video files.
- Ask me before running git push.
- Never invent accuracy numbers. Only report metrics we actually measured.