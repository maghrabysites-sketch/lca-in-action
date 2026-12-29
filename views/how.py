import streamlit as st

import course

st.title("How it works", anchor=False)
st.html('<p class="lead">You think first, on paper. The screen then shows you what was right, what was wrong, and why.</p>')

st.header("One day, six steps", anchor=False)
st.html('<ol class="steps">' + "".join(f"<li><b>{t}</b><p>{d}</p></li>" for t, d in [
    ("Worksheet", "Take a blank page and a pen. Solve the task from memory, with every source closed. There is nothing to upload. A scan or a photo helps you compare your work on the last day."),
    ("Lesson", "Answer short questions by pressing a box. Every answer comes with its reason. Then correct your worksheet in red, point by point: what is often written, and what it should be."),
    ("Paper break", "Look at the map of the day, cover the screen, and redraw the map from memory."),
    ("Test", f"The pass mark is {course.PASS} out of 100. If you do not pass, take a new test at the same level with other questions. After the test, the key sentences of the day open for you to write by hand."),
    ("Review", "On a later day, the questions you missed come back, until you answer them correctly after a night's sleep."),
    ("Proposal part", "Use the topic of the day in the LCA work package of a European project proposal."),
]) + "</ol>")

st.header("Why you learn this way", anchor=False)
for col, (t, d) in zip(st.columns(3, gap="medium"), [
    ("Retrieval practice", "You recall the idea before you see it. This shows what you really know, and helps you remember it."),
    ("Learning from mistakes", "A wrong answer is a start. The page explains it, links it to your earlier mistakes on the same idea, and checks it again later."),
    ("From habit to life cycle thinking", "**My learning indicators** show how your way of thinking moves, from one product to the whole life cycle."),
]):
    col.markdown(f"**{t}**  \n{d}")

st.header("LCA Code of Practice", anchor=False)
st.markdown("When you are not sure what to do, open the **LCA Code of Practice** on the lessons page. It has short articles on data, missing values, balance, CO₂e and checks. Each one shows where it comes from: ISO 14044, the European Union method, or a rule of this course. It is a draft under review, not an official standard.")

st.header("What you need", anchor=False)
st.markdown("""
- Paper, a blue or black pen, and a red pen
- About 90 minutes a day. If you miss a day, continue with the next one and do not double it
- One device and one browser, because your answers and progress stay there
""")
st.page_link("views/lessons.py", label="**Open the lessons**")
course.foot()
