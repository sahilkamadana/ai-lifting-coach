from datetime import datetime
from pathlib import Path

import streamlit as st
import pandas as pd
from stats import get_prs, e1rm_history, weekly_sets, get_targets
from video_analysis import LIFTS, analyze_video

st.title("AI Lifting Coach")

st.subheader("Next session targets")
targets = pd.DataFrame(
    [(exercise, w, r, note) for exercise, (w, r, note) in get_targets().items()],
    columns=["Lift", "Weight (lb)", "Reps", "Note"],
)
st.dataframe(targets, hide_index=True)
st.caption("Stalled means no new best estimated 1RM in the last 3 sessions.")

prs = get_prs()

st.subheader("Estimated 1RM over time")
lift = st.selectbox("Pick a lift", sorted(prs.keys()))
history = e1rm_history(lift)
df = pd.DataFrame({"e1RM": list(history.values())},
                  index=pd.to_datetime(list(history.keys())))
st.line_chart(df.sort_index())

st.subheader("Hard sets per week")
weeks = weekly_sets()
weeks_df = pd.DataFrame({"sets": list(weeks.values())},
                        index=[f"{year}-W{week:02d}" for year, week in weeks])
st.bar_chart(weeks_df.sort_index())

st.subheader("Personal records (estimated 1RM)")
for exercise, e1rm in prs.items():
    st.write(exercise, round(e1rm))

st.subheader("Lift video analysis")
video_lift = st.selectbox("Which lift is in the video?", list(LIFTS))
upload = st.file_uploader("Upload a lift video", type=["mov", "mp4"])
if upload is not None:
    if st.button("Analyze"):
        # Add the time to the name so an upload never overwrites another video
        name = Path(upload.name)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = Path("videos") / f"{name.stem}_{stamp}{name.suffix.lower()}"
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(upload.getbuffer())
        st.session_state.pop("video_result", None)
        try:
            with st.spinner("Analyzing video..."):
                result = analyze_video(path, video_lift)
            # Streamlit reruns this file on every click, so remember the result
            st.session_state["video_result"] = (upload.file_id, result)
        except ValueError as error:
            st.error(f"Analysis failed: {error}")

    file_id, result = st.session_state.get("video_result", (None, None))
    if file_id == upload.file_id:
        slowdown = result["slowdown"]
        left, right = st.columns(2)
        left.metric("Reps", result["reps"])
        right.metric("Slowdown, first to last rep (estimate)",
                     "n/a" if slowdown is None else f"{slowdown:.0f}%")
        st.write("Lift:", result["lift"])
        table = pd.DataFrame({
            "Rep": range(1, result["reps"] + 1),
            "Seconds": [round(t, 2) for t in result["rep_times"]],
        })
        if result["depth_results"] is not None:
            table["Depth (estimate)"] = ["hit" if d else "too high"
                                         for d in result["depth_results"]]
            st.caption("Depth is a rough estimate and depends on the camera angle.")
        st.dataframe(table, hide_index=True)
        st.caption("Negative slowdown means the last rep was faster.")
        st.video(result["annotated_path"])
