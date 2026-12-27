import streamlit as st

import course

st.title(f"About {course.NAME}", anchor=False)
st.markdown(f"""
This course teaches environmental life cycle assessment (LCA) to anyone who wants to use it.
The open question and the moving pictures use everyday products. The first lessons use construction examples, and more fields will follow.

Created by **{course.AUTHOR}**  \n{course.BIO}

### What the numbers mean
All environmental values in the lessons and sheets are **invented for practice**. They show the method, not real products.
A real study needs a documented database, its version and its licence.

### The method behind it
The lessons follow the four phases of LCA in ISO 14040 and ISO 14044: goal and scope, inventory analysis,
impact assessment, and interpretation. The fifth step, "Full LCA", is our own training step.

### Your answers
Your answers and progress stay in your browser on this device. The app does not send them to a server.
Use **Download my answers** in the lessons to give them to your trainer.

### Status
Trial version {course.VERSION}. The questions still need review by an LCA expert and, for the building examples, a structural engineer.
""")
course.foot()
