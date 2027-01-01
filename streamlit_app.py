import importlib

import streamlit as st

import course

importlib.reload(course)  # an update online can leave the old module in memory

st.set_page_config(page_title=course.NAME, page_icon=str(course.ROOT / "assets/mark.png"), layout="wide")
st.html(course.CSS)
st.logo(str(course.ROOT / "assets/mark.svg"), size="large")
page = st.navigation([
    st.Page("views/home.py", title="Home", default=True),
    st.Page("views/how.py", title="How it works"),
    st.Page("views/journey.py", title="See a process"),
    st.Page("views/boundary.py", title="Draw a boundary"),
    st.Page("views/lessons.py", title="Lessons and tests"),
    st.Page("views/matrix.py", title="Matrix sheet"),
    st.Page("views/register.py", title="Register"),
    st.Page("views/about.py", title="About"),
], position="top")
course.tabs()
# Tells the front page (docs/index.html) that the course is open, so it can hide its "Wake it up" bar.
st.html("<script>window.top.postMessage('lca-in-action-open','*')</script>", unsafe_allow_javascript=True)
page.run()
