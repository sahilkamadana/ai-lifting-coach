import streamlit as st
import pandas as pd
from stats import get_prs, e1rm_history

st.title("AI Lifting Coach")

prs = get_prs()

st.subheader("Estimated 1RM over time")
lift = st.selectbox("Pick a lift", sorted(prs.keys()))
history = e1rm_history(lift)
df = pd.DataFrame({"e1RM": list(history.values())},
                  index=pd.to_datetime(list(history.keys())))
st.line_chart(df.sort_index())

st.subheader("Personal records (estimated 1RM)")
for exercise, e1rm in prs.items():
    st.write(exercise, round(e1rm))