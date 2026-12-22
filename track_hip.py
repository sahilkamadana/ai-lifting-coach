import sys
from pathlib import Path

import cv2
import mediapipe as mp

from video_db import save_video_result

MODEL = "models/pose_landmarker_full.task"
HIP = 24   # right hip
KNEE = 26  # right knee
ANKLE = 28  # right ankle
MIN_REP = 0.5  # seconds below the line, anything faster is ignored


def analyze_video(path):
    """Count squat reps in a video, save the result, and write an annotated copy."""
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
    points = []  # (frame number, hip height, knee height)
    joints = {}  # frame number -> hip, knee, ankle landmarks, for drawing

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
                joints[frame_num] = [body[HIP], body[KNEE], body[ANKLE]]
            frame_num += 1

    cap.release()
    if not points:
        raise ValueError("no person found in this video")

    # drop = hip - knee: about -0.25 standing, about 0 at the bottom.
    # Camera movement shifts both joints, so subtracting mostly cancels it out.
    ordered = sorted(hip - knee for _, hip, knee in points)
    top = ordered[int(len(ordered) * 0.05)]
    bottom = ordered[int(len(ordered) * 0.95)]
    line = (top + bottom) / 2

    reps = []  # (seconds, hit depth?)
    rep_ends = []  # frame number where each rep finished
    is_down = False
    start = 0
    deepest = 0
    for f, hip, knee in points:
        drop = hip - knee
        if drop > line and not is_down:
            is_down = True
            start = f
            deepest = drop
        elif is_down:
            deepest = max(deepest, drop)
            if drop < line:
                is_down = False
                seconds = (f - start) / fps
                if seconds >= MIN_REP:
                    reps.append((seconds, deepest > 0))
                    rep_ends.append(f)
                else:
                    print("IGNORED dip at", round(start / fps, 1), "sec")

    slowdown = None  # needs at least 2 reps to compare
    if len(reps) >= 2:
        first, last = reps[0][0], reps[-1][0]
        slowdown = (last - first) / first * 100

    # Second pass: draw the leg and rep count on every frame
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
        leg = [(int(p.x * width), int(p.y * height)) for p in joints.get(frame_num, [])]
        for a, b in zip(leg, leg[1:]):
            cv2.line(frame, a, b, (0, 255, 0), size)
        for spot in leg:
            cv2.circle(frame, spot, size * 2, (0, 0, 255), -1)

        done = sum(end <= frame_num for end in rep_ends)
        cv2.putText(frame, f"Reps: {done}", (size * 6, size * 16),
                    cv2.FONT_HERSHEY_SIMPLEX, height / 500, (255, 255, 255), size)
        writer.write(frame)
        frame_num += 1

    cap.release()
    if writer is not None:
        writer.release()

    rep_times = [seconds for seconds, _ in reps]
    depth_results = [depth for _, depth in reps]
    save_video_result(path, rep_times, sum(depth_results), slowdown)  # True counts as 1

    return {
        "reps": len(reps),
        "rep_times": rep_times,
        "depth_results": depth_results,
        "slowdown": slowdown,
        "annotated_path": annotated_path,
    }


if __name__ == "__main__":
    result = analyze_video(sys.argv[1] if len(sys.argv) > 1 else "videos/squat1.mov")
    print("reps counted:", result["reps"])
    for n, (t, depth) in enumerate(zip(result["rep_times"], result["depth_results"]), start=1):
        print("rep", n, round(t, 2), "sec,", "depth hit" if depth else "too high")
    if result["slowdown"] is not None:
        print("slowdown, first to last rep:", round(result["slowdown"]), "%")
    print("saved", result["annotated_path"], "and a row in lifts.db")
