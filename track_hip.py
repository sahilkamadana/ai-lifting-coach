import cv2
import mediapipe as mp

VIDEO = "videos/squat1.mov"
MODEL = "models/pose_landmarker_full.task"
HIP = 24   # right hip
KNEE = 26  # right knee
MIN_REP = 0.5  # seconds below the line, anything faster is ignored

options = mp.tasks.vision.PoseLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=MODEL),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
)

cap = cv2.VideoCapture(VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS)
points = []  # (frame number, hip height, knee height)

with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
    frame_num = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ms = int(frame_num * 1000 / fps)
        result = landmarker.detect_for_video(image, ms)
        if result.pose_landmarks:
            body = result.pose_landmarks[0]
            points.append((frame_num, body[HIP].y, body[KNEE].y))
        frame_num += 1

cap.release()

ordered = sorted(hip for _, hip, _ in points)
top = ordered[int(len(ordered) * 0.05)]
bottom = ordered[int(len(ordered) * 0.95)]
line = (top + bottom) / 2

reps = []  # (seconds, hit depth?)
is_down = False
start = 0
deepest = 0
for f, hip, knee in points:
    if hip > line and not is_down:
        is_down = True
        start = f
        deepest = hip - knee
    elif is_down:
        deepest = max(deepest, hip - knee)
        if hip < line:
            is_down = False
            seconds = (f - start) / fps
            if seconds >= MIN_REP:
                reps.append((seconds, deepest > 0))
            else:
                print("IGNORED dip at", round(start / fps, 1), "sec")

print("reps counted:", len(reps))
for n, (t, depth) in enumerate(reps, start=1):
    print("rep", n, round(t, 2), "sec,", "depth hit" if depth else "too high")

if len(reps) >= 2:
    first, last = reps[0][0], reps[-1][0]
    print("slowdown, first to last rep:", round((last - first) / first * 100), "%")