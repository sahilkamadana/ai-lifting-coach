import streamlit as st
from stats import get_prs

st.title("AI Lifting Coach")

st.subheader("Personal records (estimated 1RM)")
for exercise, e1rm in get_prs().items():
    st.write(exercise, round(e1rm))