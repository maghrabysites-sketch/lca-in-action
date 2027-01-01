import base64
import html

import streamlit as st

import course


def data(name, kind):
    return f"data:image/{kind};base64," + base64.b64encode((course.ROOT / "assets" / name).read_bytes()).decode()


mark = data("mark.svg", "svg+xml")
with st.container(key="hero"):
    st.html(f"""<div class="scene" role="img" aria-label="Fields, a factory, a ship and a town at sunrise" style="background-image:url('{data("hero.svg", "svg+xml")}')"></div>""")
    with st.container(key="panel"):
        st.html('<p class="kick">Online short course</p>')
        st.title(course.NAME, anchor=False)
        st.html('<p class="lead">Life cycle assessment for anyone who makes, buys, designs or studies products.</p>'
                f'<div class="by" style="margin:0"><img src="{mark}" alt="">'
                f"<p>Presented by<b>{course.AUTHOR}</b></p></div>")
        with st.container(key="main_link"):
            st.page_link("views/register.py", label="**Register**", width="stretch")
        st.page_link("views/lessons.py", label="**Open the lessons**", width="stretch")
        if not st.context.is_embedded:  # inside the front door, its own button does this
            st.page_link(course.DOOR, label="**Download the app**", width="stretch")

st.html('<div class="facts wide">' + "".join(f"<div><span>{a}</span><b>{b}</b></div>" for a, b in [
    ("Length", "10 days"), ("Effort", "About 90 minutes a day"), ("Level", "No LCA background"),
    ("Method", "Paper first, then screen"), ("Pass mark", f"{course.PASS} out of 100"),
]) + "</div>")

st.html('<div style="height:26px"></div>')
left, right = st.columns([1, 1], gap="large", vertical_alignment="center")
with left:
    st.header("What you will be able to do", anchor=False)
    st.markdown("""
- Say which **service** a product gives, before you compare it with another one
- Draw what is inside a study, and what is left out
- Calculate a small LCA by hand, and see where the largest impact is
- Read an LCA result and ask the right questions about it
- Plan the LCA work in a European project proposal

**Learning starts with a mistake.** Try the question: a wrong answer shows you why that answer is wrong.
""")
    st.page_link("views/how.py", label="**See how it works**")
with right:
    st.iframe((course.ROOT / "content/sample.html").read_text(encoding="utf-8"), height="content")

with st.container(key="band"):
    st.html('<div class="tint"></div>')
    left, right = st.columns([4, 6], gap="large", vertical_alignment="center")
    with left:
        st.header("Follow a product", anchor=False)
        st.markdown("See a T-shirt from the cotton field to the end of its life. Each moving picture is one process, with what goes in and what comes out.")
        st.page_link("views/journey.py", label="**See every process**")
        st.page_link("views/boundary.py", label="**Draw a system boundary**")
    with right:
        journey = (course.ROOT / "content/journey.html").read_text(encoding="utf-8")
        st.iframe(journey.replace("<main>", '<main class="mini auto">'), height="content")

st.header("Syllabus", anchor=False)
st.markdown("Every day has a paper task, a lesson, a test and a part on writing European project proposals.")
st.html('<div class="syl">' + "".join(
    f'<details class="{"open" if n <= course.READY else ""}"><summary><span>Day {n}</span><b>{topic}</b>'
    f'<em>{"Ready" if n <= course.READY else "In preparation"}</em></summary>'
    f"<dl><dt>Part of LCA</dt><dd>{part}</dd><dt>Proposal part</dt><dd>{link}</dd></dl></details>"
    for n, topic, part, link in course.SYLLABUS) + "</div>")
st.caption(f"The lessons use examples from {', '.join(course.FIELDS).lower()} for now. More fields will follow.")

st.header("Who it is for", anchor=False)
for col, (t, d) in zip(st.columns(4, gap="medium"), [
    ("Students and teachers", "Learn the method from zero, with a pen and short questions."),
    ("Designers and engineers", "Compare two solutions by the service they give."),
    ("Companies and public bodies", "Read an LCA result and ask the right questions about it."),
    ("Project and communication teams", "Plan the LCA work, and explain results without green claims you cannot support."),
]):
    col.markdown(f"**{t}**  \n{d}")

st.header("Your instructor", anchor=False)
st.html(f'<div class="lead2"><img src="{mark}" alt=""><p><b>{course.AUTHOR}</b>'
        f"{html.escape(course.BIO)}<br>"
        "The course grew from real notes, questions and mistakes.</p></div>")
course.foot()
