# LCA in Action

A training app that teaches life cycle assessment. It is for anyone who makes, buys, designs or studies products. The lessons use construction examples for now. Created by Eng. Maghraby Elseify.

Trial version: all environmental values are invented for practice.

## Run it
    pip install -r requirements.txt
    streamlit run streamlit_app.py

## Settings (Streamlit: App settings, Secrets)
    access_code = "at least 8 characters"
    content_key = "the key that opens the lessons"
    register_form = "https://docs.google.com/forms/d/e/.../viewform"

During the trial the lessons ask for no code. Add `ask_code = "yes"` to Secrets to ask for `access_code`; without a good code the lessons then stay closed. Never write the code in this repository.

## Where things are
- `course.py`: course name, version, syllabus, access code check
- `docs/`: the front door with the app name and icon, served by GitHub Pages
- `views/`: the pages of the app
- `content/`: open pages, and lessons as locked files

## Rights
All rights reserved.

## LCA Hubs Mechanic
`.github/workflows/mechanic.yml` opens every LCA app each day like a visitor: front page, app, title, error boxes, and it wakes a sleeping app. Every third day it also opens every page and tab, sends 8 visitors at once and checks phone width. It reports and changes nothing. To add an app, add it to `scripts/mechanic/apps.json` and its name to the list in the workflow. To change the rhythm, edit `deepEveryDays` there.
