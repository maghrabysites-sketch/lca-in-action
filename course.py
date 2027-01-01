"""Course facts and shared parts of every page. Change the course name here only."""
import hashlib
import hmac
import time
from pathlib import Path

import streamlit as st
from cryptography.fernet import Fernet, InvalidToken

ROOT = Path(__file__).parent
NAME = "LCA in Action"
AUTHOR = "Eng. Maghraby Elseify"
BIO = ("Sustainability & Innovation Leader | Civil Engineer with 15 years in contracting, business management "
       "and EU-funded R&I | Circular Economy · Green Construction")
DOOR = "https://maghrabysites-sketch.github.io/lca-in-action/"  # the page that installs the app with its own icon
VERSION = "0.15.0"
PASS = 80  # pass mark of every test, out of 100
MIN_CODE = 8
MAX_WRONG, WINDOW = 20, 15 * 60  # wrong codes allowed for the whole app in 15 minutes

# Fields of the examples. Add a field here when its lessons are ready.
FIELDS = ["Construction"]

# Day, topic, part of LCA, what the proposal part practises.
SYLLABUS = [
    (1, "The LCA phases", "Goal and scope", "What the LCA work package needs from the others, and what it gives back"),
    (2, "Functional unit and reference flow", "Goal and scope", "One functional unit for all work packages"),
    (3, "System boundary", "Goal and scope", "Boundary and partner roles"),
    (4, "Inventory: inputs and outputs", "Inventory", "Data requests and dates"),
    (5, "Rewrite days 1 to 4 from memory", "Review", "A one-page LCA work package from memory"),
    (6, "Impact calculation by hand", "Impact assessment", "Read a real call: which results must the LCA support?"),
    (7, "Allocation and data quality", "Inventory", "Invented partners, their roles and their data risks"),
    (8, "Hotspots and sensitivity", "Interpretation", "Tasks and dates that let a hotspot change the pilot"),
    (9, "Social LCA basics", "Beyond the environment", "Social and cost work, deliverables and risks"),
    (10, "Self-test: one mini LCA", "All four phases", "Defend your work package in front of the partners"),
]
READY = 5  # days that learners can open now

CSS = """<style>
.block-container{max-width:1120px;padding-top:3.75rem;padding-bottom:3rem}
[data-testid="stHeader"]{border-bottom:3px solid;border-image:linear-gradient(90deg,#5b7fe0,#4bab1f 50%,#d9a400) 1}
.lead{font-size:20px;line-height:1.5;color:#4b567c;max-width:44ch;margin:0 0 8px}
.by{display:flex;gap:16px;align-items:center;margin:0 0 18px;padding-top:12px}.by img{width:74px;height:auto}.by p{margin:0;font-size:15px;line-height:1.35;color:#4b567c}.by b{display:block;font-size:18px;color:#16224a}
.wide{width:100vw;margin-left:calc(50% - 50vw)}[data-testid="stMain"]{overflow-x:clip}
.st-key-hero{position:relative;min-height:560px;margin-top:-1rem;justify-content:center;gap:12px!important}
.scene{position:absolute;inset:0 auto 0 calc(50% - 50vw);width:100vw;background:#3c599f center right/cover no-repeat}
.stApp .st-key-hero>div:has(.scene){position:static}
.st-key-panel{position:relative;background:#fff;width:min(500px,100%)!important;padding:34px 36px 32px;border-top:6px solid #d9a400;gap:12px!important}
.kick{margin:0;font-size:15px;font-weight:700;color:#11693a}
.facts{background:#142a63;color:#fff;display:flex;justify-content:center;flex-wrap:wrap;gap:0 56px;padding:22px 24px}.facts div{padding:6px 0}.facts span{display:block;font-size:14px;color:#c9d5f3}.facts b{font-size:19px;font-weight:700}
.st-key-band{position:relative;padding:46px 0}.st-key-band .tint{position:absolute;inset:0 auto 0 calc(50% - 50vw);width:100vw;background:#142a63}.stApp .st-key-band>div:has(.tint){position:static}.st-key-band [data-testid="stHorizontalBlock"]{position:relative}
.st-key-band h2,.st-key-band p{color:#fff!important}.st-key-band [data-testid="stPageLink"] a{border-color:#fff}.st-key-band [data-testid="stPageLink"] a:hover{background:#24407f}
.syl{border-top:2px solid #142a63;margin-top:6px}.syl details{border-bottom:1px solid #cfdcf5}.syl summary{display:grid;grid-template-columns:74px 1fr auto;gap:12px;align-items:baseline;padding:15px 4px;cursor:pointer;list-style:none;font-size:18px}.syl summary::-webkit-details-marker{display:none}.syl summary:hover{background:#eef3fd}
.syl summary>span:first-child{color:#4b567c;font-size:16px}.syl summary b{font-family:"Source Serif 4",Georgia,serif;font-size:21px;line-height:1.25}.syl em{font-style:normal;font-size:15px;color:#4b567c}.syl .open em{color:#11693a;font-weight:700}
.syl dl{margin:0 0 16px 90px;display:grid;grid-template-columns:auto 1fr;gap:4px 16px;font-size:16px}.syl dt{color:#4b567c}.syl dd{margin:0}
.steps{list-style:none;counter-reset:s;margin:0;padding:0;border-top:2px solid #142a63;max-width:820px}.steps li{counter-increment:s;display:grid;grid-template-columns:52px 1fr;padding:18px 4px;border-bottom:1px solid #cfdcf5;margin:0!important}.steps li::before{content:counter(s);grid-row:1/3;font:700 34px/1 "Source Serif 4",Georgia,serif;color:#11693a}.steps b{font:700 22px/1.3 "Source Serif 4",Georgia,serif}.steps p{margin:4px 0 0;font-size:17px;line-height:1.5}
.lead2{display:flex;gap:26px;align-items:center;border-left:6px solid #d9a400;padding:6px 0 6px 24px}.lead2 img{width:92px}.lead2 p{margin:0;max-width:62ch;line-height:1.5}.lead2 b{display:block;font:700 26px/1.25 "Source Serif 4",Georgia,serif}
[data-testid="stPageLink"] a{border:2px solid #142a63;border-radius:8px;padding:10px 18px;min-height:48px;justify-content:center}
.stApp .st-key-main_link [data-testid="stPageLink"] a{background:#142a63}.st-key-main_link [data-testid="stPageLink"] a *{color:#fff!important}
h1{font-size:clamp(38px,5vw,56px)!important;line-height:1.08!important;letter-spacing:-.01em}h2{font-size:34px!important}
.st-key-tabs{display:none}
@media(max-width:760px){
[data-testid="stHeader"]{display:none}
.block-container{padding:62px 14px 28px}
.st-key-tabs{display:flex!important;position:fixed;top:0;left:0;right:0;width:100%!important;z-index:999;background:#fff;border-bottom:3px solid;border-image:linear-gradient(90deg,#5b7fe0,#4bab1f 50%,#d9a400) 1;padding:4px 4px 2px;height:60px;box-sizing:border-box;align-items:center;gap:0!important;flex-wrap:nowrap!important}
.st-key-tabs>div{flex:1 1 0!important;min-width:0!important;width:auto!important}
.stApp .st-key-tabs [data-testid="stPageLink"] a{border:0;border-radius:8px;padding:5px 0;margin:0;min-height:52px;flex-direction:column;gap:1px;justify-content:center;align-items:center}
.st-key-tabs [data-testid="stPageLink"] a p{font-size:13px;line-height:1.2;white-space:nowrap}.st-key-tabs [data-testid="stPageLink"] a [data-testid="stIconMaterial"]{font-size:23px;color:#142a63}
.st-key-hero{min-height:0;padding-top:min(56vw,300px);margin-top:-1rem}.scene{bottom:auto;height:min(56vw,300px)}.st-key-panel{padding:20px 18px;width:100%!important}.st-key-panel h1{font-size:42px!important}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px;padding:16px 18px}.facts b{font-size:17px}
.syl summary{grid-template-columns:1fr auto;gap:0 10px}.syl summary b{grid-column:1/-1;grid-row:2;font-size:20px}.syl dl{margin-left:4px;grid-template-columns:1fr}.syl dd{margin-bottom:6px}
.lead2{padding-left:16px;gap:16px}.lead2 img{width:64px}.lead2 b{font-size:22px}
h2{font-size:29px!important}
}
.foot{border-top:1px solid #cfdcf5;margin-top:36px;padding-top:14px;font-size:14px;color:#4b567c}
</style>"""

FULL = """<style>
.block-container{max-width:none;padding:3.75rem 0 0}
[data-testid="stIFrame"],iframe{height:calc(100dvh - 3.75rem)!important;width:100%;display:block;border:0}
[data-testid="stMain"]{overflow:hidden!important}
@media(max-width:760px){.block-container{padding:0!important}.stApp [data-testid="stIFrame"],.stApp iframe{position:fixed;top:60px;left:0}[data-testid="stIFrame"],iframe{height:calc(100dvh - 60px)!important}}
[data-testid="stVerticalBlock"]{gap:0}
</style>"""


TABS = [
    ("views/home.py", "Home", ":material/home:"),
    ("views/journey.py", "Process", ":material/local_shipping:"),
    ("views/boundary.py", "Draw", ":material/draw:"),
    ("views/lessons.py", "Lessons", ":material/school:"),
    ("views/matrix.py", "Matrix", ":material/grid_on:"),
    ("views/register.py", "Register", ":material/how_to_reg:"),
]


def tabs():
    """Menu for phones, where the normal top menu would hide behind an arrow."""
    with st.container(key="tabs", horizontal=True):
        for page, label, icon in TABS:
            st.page_link(page, label=label, icon=icon)


def foot():
    st.html(f'<p class="foot">{NAME}, version {VERSION}. Presented by {AUTHOR}. '
            "Trial version. All environmental values are invented for practice: do not use them in a real study.</p>")
    st.page_link("views/how.py", label="How it works")
    st.page_link("views/about.py", label="About this course")


COOKIE, KEEP_DAYS = "lca_device", 365


def _pass(code):
    """What a remembered device keeps: a value made from the code, never the code itself. A new code ends it."""
    return hmac.new(code.encode(), b"lca-in-action device", hashlib.sha256).hexdigest()


def _remember(code):
    st.html(f"<script>document.cookie='{COOKIE}={_pass(code)};path=/;max-age={KEEP_DAYS * 86400};SameSite=Lax'"
            "+(location.protocol==='https:'?';Secure':'')</script>", unsafe_allow_javascript=True)


@st.cache_resource
def _wrong():
    return []


def gate():
    """Ask for the access code only when Secrets say ask_code = "yes". In the trial phase the lessons are open."""
    if setting("ask_code") != "yes":
        return
    code = setting("access_code")
    if st.session_state.get("open"):
        if st.session_state.get("keep"):
            _remember(code)
        return
    if len(code) >= MIN_CODE and hmac.compare_digest(str(st.context.cookies.get(COOKIE, "")).encode(), _pass(code).encode()):
        st.session_state["open"] = True
        return
    st.title("The lessons are for invited learners")
    if len(code) < MIN_CODE:
        st.info("The lessons are not open yet. Please come back soon.")
        foot()
        st.stop()
    with st.form("gate", border=False, width=420):
        typed = st.text_input("Access code", type="password")
        keep = st.checkbox("Remember me on this device", value=True, help="Leave this off on a shared computer.")
        sent = st.form_submit_button("Open the lessons", type="primary")
    if sent:
        now, wrong = time.time(), _wrong()
        wrong[:] = [t for t in wrong if now - t < WINDOW]
        if len(wrong) >= MAX_WRONG:
            st.error("Too many wrong codes. Try again in 15 minutes.")
        elif hmac.compare_digest(typed.strip().encode(), code.encode()):
            st.session_state["open"], st.session_state["keep"] = True, keep
            st.rerun()
        else:
            wrong.append(now)
            st.error("This code is not right. Check it and try again.")
    st.caption("You receive the code from your trainer after you register.")
    st.page_link("views/register.py", label="Register for the training")
    foot()
    st.stop()


def setting(name):
    """Read one value from Streamlit Secrets. Missing values and a missing file both give an empty text."""
    try:
        return str(st.secrets.get(name, "")).strip()
    except FileNotFoundError:
        return ""


def read(name):
    """Read a course page. The public copy of the code holds the lessons only as locked files (NAME.locked)."""
    locked = ROOT / "content" / f"{name}.locked"
    if not locked.exists():
        return (ROOT / "content" / name).read_text(encoding="utf-8")
    try:
        return Fernet(setting("content_key").encode()).decrypt(locked.read_bytes()).decode("utf-8")
    except (ValueError, InvalidToken):
        st.info("The lessons are not open yet. Please come back soon.")
        st.stop()


def full_page(name):
    """Show one course page over the whole window."""
    st.html(FULL)
    st.iframe(read(name), height=800)
