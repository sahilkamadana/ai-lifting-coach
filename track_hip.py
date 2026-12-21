import cv2
import mediapipe as mp

VIDEO = "videos/squat1.mov"
MODEL = "models/pose_landmarker_full.task"
HIP = 24  # right hip

options = mp.tasks.vision.PoseLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=MODEL),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
)

cap = cv2.VideoCapture(VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS)
hip_heights = []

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
            hip_heights.append(result.pose_landmarks[0][HIP].y)
        frame_num += 1

cap.release()
print(frame_num, "frames,", len(hip_heights), "with a person")
print("highest hip:", round(min(hip_heights), 3))
print("lowest hip:", round(max(hip_heights), 3))