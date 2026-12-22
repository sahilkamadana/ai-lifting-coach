import streamlit as st
import pandas as pd
from stats import get_prs, e1rm_history, weekly_sets, get_targets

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
                        index=list(weeks.keys()))
st.bar_chart(weeks_df.sort_index())

st.subheader("Personal records (estimated 1RM)")
for exercise, e1rm in prs.items():
    st.write(exercise, round(e1rm))