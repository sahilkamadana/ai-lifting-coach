import cv2
import mediapipe as mp

VIDEO = "videos/squat1.mov"
MODEL = "models/pose_landmarker_full.task"
HIP = 24  # right hip
MIN_REP = 0.5  # seconds below the line, anything faster is ignored

options = mp.tasks.vision.PoseLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=MODEL),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
)

cap = cv2.VideoCapture(VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS)
hips = []  # (frame number, hip height)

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
            hips.append((frame_num, result.pose_landmarks[0][HIP].y))
        frame_num += 1

cap.release()

ordered = sorted(y for _, y in hips)
top = ordered[int(len(ordered) * 0.05)]
bottom = ordered[int(len(ordered) * 0.95)]
line = (top + bottom) / 2

rep_times = []
is_down = False
start = 0
for f, y in hips:
    if y > line and not is_down:
        is_down = True
        start = f
    elif y < line and is_down:
        is_down = False  # he's back up, whether or not it counts
        seconds = (f - start) / fps
        at = round(start / fps, 1)
        if seconds >= MIN_REP:
            rep_times.append(seconds)
            print("rep", len(rep_times), "at", at, "s, took", round(seconds, 2), "s")
        else:
            print("IGNORED dip at", at, "s, took", round(seconds, 2), "s")

print("reps counted:", len(rep_times))
if len(rep_times) >= 2:
    slowdown = (rep_times[-1] - rep_times[0]) / rep_times[0] * 100
    print("slowdown, first to last rep:", round(slowdown), "%")