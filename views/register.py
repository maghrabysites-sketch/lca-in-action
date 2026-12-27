"""Registration goes to the trainer's own Google Form, so the app itself never stores personal data."""
import streamlit as st

import course

FORMS = "https://docs.google.com/forms/"

left, right = st.columns([2, 3], gap="large")
with left:
    st.title("Register", anchor=False)
    st.html('<p class="lead">For anyone who wants to use LCA in their own work. No LCA background is needed.</p>')
    st.markdown("""
**What happens next**
1. You send the form.
2. The trainer reads it and writes to you.
3. You receive the way into the lessons by email.

**Your data**

The form asks only for what the training needs. Your answers go to the trainer's Google account and are used only
to organise this training. You can ask the trainer to correct or delete them at any time.
""")
with right:
    url = course.setting("register_form")
    if url.startswith(FORMS):
        st.iframe(url.split("?")[0] + "?embedded=true", height=1050)
        st.link_button("Open the form in a new tab", url)
    else:
        st.info("Registration opens soon.")
course.foot()
