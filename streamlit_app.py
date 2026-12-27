import importlib

import streamlit as st

import course

importlib.reload(course)  # an update online can leave the old module in memory

st.set_page_config(page_title=course.NAME, page_icon=str(course.ROOT / "assets/mark.png"), layout="wide")
st.html(course.CSS)
st.logo(str(course.ROOT / "assets/mark.svg"), size="large")
page = st.navigation([
    st.Page("pages/home.py", title="Home", default=True),
    st.Page("pages/journey.py", title="See a process"),
    st.Page("pages/lessons.py", title="Lessons and tests"),
    st.Page("pages/matrix.py", title="Matrix sheet"),
    st.Page("pages/register.py", title="Register"),
    st.Page("pages/about.py", title="About"),
], position="top")
course.tabs()
page.run()
