import cv2
import mediapipe as mp

VIDEO = "videos/squat1.mov"
MODEL = "models/pose_landmarker_full.task"

# grab the middle frame of the video
cap = cv2.VideoCapture(VIDEO)
total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
cap.set(cv2.CAP_PROP_POS_FRAMES, total // 2)
ok, frame = cap.read()
cap.release()
if not ok:
    raise SystemExit("Could not read the video. Check the file name.")

# run the pose model on that frame
options = mp.tasks.vision.PoseLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=MODEL)
)
with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = landmarker.detect(image)

if not result.pose_landmarks:
    raise SystemExit("No person found in this frame.")

# draw a green dot on each leg joint
points = result.pose_landmarks[0]
h, w = frame.shape[:2]
joints = {"L hip": 23, "L knee": 25, "L ankle": 27,
          "R hip": 24, "R knee": 26, "R ankle": 28}
for name, i in joints.items():
    p = points[i]
    print(name, "visibility:", round(p.visibility, 2))
    cv2.circle(frame, (int(p.x * w), int(p.y * h)), 10, (0, 255, 0), -1)

cv2.imwrite("videos/check.jpg", frame)
print("saved videos/check.jpg")