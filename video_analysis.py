import math
import sys
from pathlib import Path

import cv2
import mediapipe as mp

from video_db import save_video_result

MODEL = "models/pose_landmarker_full.task"
MIN_REP = 0.5  # seconds past the line, anything faster is ignored

# MediaPipe landmark numbers for the right side; the left side is one less
SHOULDER, ELBOW, WRIST = 12, 14, 16
HIP, KNEE, ANKLE = 24, 26, 28
ARM = (SHOULDER, ELBOW, WRIST)
LEG = (HIP, KNEE, ANKLE)
BODY = (SHOULDER, HIP, KNEE)

# lift -> (joints to track, how the middle joint looks at the start of a rep)
LIFTS = {
    "squat": (LEG, "straight"),
    "leg press": (LEG, "straight"),
    "bench": (ARM, "straight"),
    "incline db": (ARM, "straight"),
    "dips": (ARM, "straight"),
    "barbell row": (ARM, "straight"),
    "lat pulldown": (ARM, "straight"),
    "pullups": (ARM, "straight"),
    "curls": (ARM, "straight"),
    "ohp": (ARM, "bent"),
    "tricep pushdown": (ARM, "bent"),
    "deadlift": (BODY, "bent"),
    "rdl": (BODY, "straight"),
}
MIN_ANGLE_RANGE = 30   # degrees, less movement than this is not a lift
MIN_SQUAT_RANGE = 0.1  # same idea for squats, as a fraction of frame height


def joint_angle(a, b, c):
    """Angle in degrees at point b, between the lines b-a and b-c."""
    angle = math.degrees(math.atan2(c[1] - b[1], c[0] - b[0])
                         - math.atan2(a[1] - b[1], a[0] - b[0]))
    angle = abs(angle) % 360
    return 360 - angle if angle > 180 else angle


def count_reps(signal, fps, min_range):
    """Find reps in a list of (frame number, value).

    The value must be low at the start of a rep and high in the middle.
    Returns a list of (start frame, end frame, highest value).
    """
    ordered = sorted(value for _, value in signal)
    low = ordered[int(len(ordered) * 0.05)]
    high = ordered[int(len(ordered) * 0.95)]
    if high - low < min_range:
        return []
    line = (low + high) / 2

    reps = []
    ready = False  # seen in the start position yet?
    in_rep = False
    start = peak = 0
    for f, value in signal:
        if value > line:
            if in_rep:
                peak = max(peak, value)
            elif ready:
                in_rep = True
                start, peak = f, value
        elif value < line:
            ready = True
            if in_rep:
                in_rep = False
                if (f - start) / fps >= MIN_REP:
                    reps.append((start, f, peak))
    return reps


def analyze_video(path, lift="squat"):
    """Count reps in a video, save the result, and write an annotated copy."""
    joint_ids, start_position = LIFTS[lift]
    path = str(path)
    annotated_path = str(Path(path).with_name(Path(path).stem + "_annotated.mp4"))

    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=MODEL),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
    )

    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not cap.isOpened() or fps <= 0:
        raise ValueError("could not read this video")
    bodies = {}  # frame number -> all body landmarks

    with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
        frame_num = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            height, width = frame.shape[:2]
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            ms = int(frame_num * 1000 / fps)
            result = landmarker.detect_for_video(image, ms)
            if result.pose_landmarks:
                bodies[frame_num] = result.pose_landmarks[0]
            frame_num += 1

    cap.release()
    if not bodies:
        raise ValueError("no person found in this video")

    # Use the side of the body the camera sees better
    def visibility(ids):
        return sum(body[i].visibility for body in bodies.values() for i in ids)

    left_ids = tuple(i - 1 for i in joint_ids)
    if visibility(left_ids) > visibility(joint_ids):
        joint_ids = left_ids
    joints = {f: [body[i] for i in joint_ids] for f, body in bodies.items()}

    signal = []  # (frame number, value that is low at the start of a rep)
    for f, (a, b, c) in joints.items():
        if lift == "squat":
            # hip - knee: about -0.25 standing, about 0 at the bottom.
            # Camera movement shifts both joints, so subtracting mostly cancels it.
            value = a.y - b.y
        else:
            # use pixels, because x and y have different scales
            angle = joint_angle(*[(p.x * width, p.y * height) for p in (a, b, c)])
            value = angle if start_position == "bent" else 180 - angle
        signal.append((f, value))

    reps = count_reps(signal, fps, MIN_SQUAT_RANGE if lift == "squat" else MIN_ANGLE_RANGE)
    rep_ends = [end for _, end, _ in reps]
    rep_times = [(end - start) / fps for start, end, _ in reps]
    # depth only makes sense for squats: did the hip get below the knee?
    depth_results = [peak > 0 for _, _, peak in reps] if lift == "squat" else None

    slowdown = None  # needs at least 2 reps to compare
    if len(rep_times) >= 2:
        first, last = rep_times[0], rep_times[-1]
        slowdown = (last - first) / first * 100

    # Second pass: draw the tracked joints and rep count on every frame
    cap = cv2.VideoCapture(path)
    writer = None
    frame_num = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        height, width = frame.shape[:2]
        if writer is None:
            codec = cv2.VideoWriter_fourcc(*"avc1")  # H.264, which browsers can play
            writer = cv2.VideoWriter(annotated_path, codec, fps, (width, height))
            if not writer.isOpened():
                raise ValueError("could not create " + annotated_path)

        size = max(2, height // 200)  # scale the drawing to the video
        # landmarks run 0 to 1, so multiply by the frame size to get pixels
        limb = [(int(p.x * width), int(p.y * height)) for p in joints.get(frame_num, [])]
        for a, b in zip(limb, limb[1:]):
            cv2.line(frame, a, b, (0, 255, 0), size)
        for spot in limb:
            cv2.circle(frame, spot, size * 2, (0, 0, 255), -1)

        done = sum(end <= frame_num for end in rep_ends)
        cv2.putText(frame, f"Reps: {done}", (size * 6, size * 16),
                    cv2.FONT_HERSHEY_SIMPLEX, height / 500, (255, 255, 255), size)
        writer.write(frame)
        frame_num += 1

    cap.release()
    if writer is not None:
        writer.release()

    depth_hits = None if depth_results is None else sum(depth_results)  # True counts as 1
    save_video_result(path, rep_times, depth_hits, slowdown, lift)

    return {
        "lift": lift,
        "reps": len(reps),
        "rep_times": rep_times,
        "depth_results": depth_results,
        "slowdown": slowdown,
        "annotated_path": annotated_path,
    }


if __name__ == "__main__":
    # usage: python video_analysis.py videos/bench1.mov bench
    video = sys.argv[1] if len(sys.argv) > 1 else "videos/squat1.mov"
    lift = sys.argv[2] if len(sys.argv) > 2 else "squat"
    if lift not in LIFTS:
        raise SystemExit("unknown lift, pick one of: " + ", ".join(LIFTS))
    result = analyze_video(video, lift)
    print(lift, "reps counted:", result["reps"])
    for n, t in enumerate(result["rep_times"], start=1):
        depth = ""
        if result["depth_results"] is not None:
            depth = ", depth hit" if result["depth_results"][n - 1] else ", too high"
        print("rep", n, round(t, 2), "sec" + depth)
    if result["slowdown"] is not None:
        print("slowdown, first to last rep:", round(result["slowdown"]), "%")
    print("saved", result["annotated_path"], "and a row in lifts.db")
