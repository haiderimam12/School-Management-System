import json
from pathlib import Path
from datetime import datetime

import streamlit as st

# ──────────────────────────────────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Student Management Portal",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATABASE = "school_data.json"


# ──────────────────────────────────────────────────────────────────────────
# DATA LAYER (same contract as the original CLI script)
# ──────────────────────────────────────────────────────────────────────────
def load_data():
    if Path(DATABASE).exists():
        with open(DATABASE, "r") as f:
            content = f.read()
            if content:
                return json.loads(content)
    return {"student": [], "teacher": []}


def save(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


def validate_email(email: str) -> bool:
    return "@" in email and "." in email


if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

if "page" not in st.session_state:
    st.session_state.page = "Overview"

if "nav_open" not in st.session_state:
    st.session_state.nav_open = False


# ──────────────────────────────────────────────────────────────────────────
# SIMPLE, FLAT CSS
# ──────────────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root{
    --bg:#f6f7f9;
    --surface:#ffffff;
    --surface-2:#f1f3f6;
    --border:#e3e6eb;
    --text:#1d222b;
    --text-dim:#68707d;
    --text-faint:#9aa1ac;
    --accent:#3966df;
    --accent-soft:rgba(57,102,223,0.09);
    --good:#1f9d5c;
    --bad:#d13b4d;
    --radius:10px;
}

html, body, [class*="css"]{
    font-family:'Inter', sans-serif;
    color:var(--text);
}
.stApp{ background:var(--bg); }

#MainMenu, footer, header{visibility:hidden;}
section[data-testid="stSidebar"]{display:none;}

/* Fixed-width app shell: keeps the same width on every page so nothing
   shrinks/expands when switching to pages with different content
   (tables, expanders, long search results, etc). */
html, body{ overflow-x:hidden; width:100%; }
[data-testid="stAppViewContainer"]{ overflow-x:hidden; }
.block-container{
    padding-top:1.25rem; padding-bottom:3rem;
    max-width:1040px; width:1040px;
}
@media (max-width:1080px){
    .block-container{ width:100%; max-width:100%; }
}
[data-testid="stExpander"], [data-testid="stTable"], table{
    max-width:100%; overflow-x:auto;
}

/* Prevent layout/scroll jump on rerun, and hide the scrollbar itself
   while keeping the page scrollable. */
html{ scroll-behavior:auto; }
* { scroll-behavior:auto !important; }

html, body{
    scrollbar-width:none;         /* Firefox */
    -ms-overflow-style:none;      /* IE / old Edge */
}
html::-webkit-scrollbar,
body::-webkit-scrollbar,
.main::-webkit-scrollbar,
section.main::-webkit-scrollbar,
[data-testid="stAppViewContainer"]::-webkit-scrollbar,
[data-testid="stAppViewContainer"] *::-webkit-scrollbar{
    display:none;                 /* Chrome / Safari / Edge (Chromium) */
    width:0; height:0;
}

h1,h2,h3{ font-family:'Inter', sans-serif; font-weight:700; color:var(--text); }

/* Page header */
.page-title{ font-size:1.55rem; font-weight:700; margin:0 0 0.2rem 0; letter-spacing:-0.01em; }
.page-sub{ color:var(--text-dim); font-size:0.9rem; margin-bottom:1.3rem; line-height:1.5; }

/* Flat cards */
.card{
    background:var(--surface);
    border:1px solid var(--border);
    border-radius:var(--radius);
    padding:1.3rem 1.4rem;
}

/* Metric tiles */
.metric-tile{
    background:var(--surface);
    border:1px solid var(--border);
    border-radius:var(--radius);
    padding:1.1rem 1.2rem;
}
.metric-label{ font-size:0.72rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-faint); font-weight:600; margin-bottom:0.3rem; }
.metric-value{ font-size:1.7rem; font-weight:700; color:var(--text); line-height:1; }
.metric-foot{ font-size:0.76rem; color:var(--text-dim); margin-top:0.4rem; }

.section-label{ font-size:0.75rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--accent); font-weight:700; margin:0 0 0.6rem 2px; }

/* Person rows */
.person-row{
    display:flex; align-items:center; justify-content:space-between;
    padding:0.75rem 0.9rem; border-radius:var(--radius);
    border:1px solid var(--border); background:var(--surface);
    margin-bottom:0.5rem;
}
.avatar{
    width:34px; height:34px; border-radius:8px;
    display:flex; align-items:center; justify-content:center;
    font-weight:700; font-size:0.85rem;
    background:var(--accent-soft); color:var(--accent);
    margin-right:0.8rem; flex-shrink:0;
}
.person-name{ font-weight:600; color:var(--text); font-size:0.92rem; }
.person-meta{ color:var(--text-faint); font-size:0.76rem; margin-top:1px; }
.pill{ font-size:0.68rem; font-weight:700; padding:0.25rem 0.6rem; border-radius:999px; background:var(--accent-soft); color:var(--accent); }
.pill-good{ background:rgba(31,157,92,0.10); color:var(--good); }

.empty-state{ text-align:center; color:var(--text-faint); padding:2.2rem; border:1px dashed var(--border); border-radius:var(--radius); background:var(--surface); }

/* Inputs */
.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div{
    background:var(--surface) !important;
    border:1px solid var(--border) !important;
    border-radius:8px !important;
    color:var(--text) !important;
}
.stTextInput input:focus, .stNumberInput input:focus{
    border-color:var(--accent) !important;
    box-shadow:0 0 0 1px var(--accent) !important;
}
label{ color:var(--text-dim) !important; font-size:0.82rem !important; font-weight:500 !important; }

/* Buttons (generic) */
.stButton>button, .stFormSubmitButton>button{
    background:var(--accent) !important;
    color:#ffffff !important;
    border:none !important;
    border-radius:8px !important;
    font-weight:600 !important;
    padding:0.5rem 1.1rem !important;
    box-shadow:none !important;
}
.stButton>button:hover, .stFormSubmitButton>button:hover{ filter:brightness(1.08); }
.stButton>button:active, .stFormSubmitButton>button:active{ transform:none !important; }

hr{ border-color:var(--border); }

/* ═══════════════════════════ NAVBAR ═══════════════════════════ */
.st-key-topbar{
    display:flex; align-items:center; justify-content:space-between;
    width:100%;
    padding:0.65rem 1.1rem; margin-bottom:0.7rem;
    background:var(--surface); border:1px solid var(--border); border-radius:var(--radius);
    box-shadow:0 1px 2px rgba(16,24,40,0.03);
}
.st-key-topbar .stColumn{ display:flex; align-items:center; }
.brand{ display:flex; align-items:center; gap:0.7rem; }
.brand svg{ display:block; flex-shrink:0; }
.brand-text{ display:flex; flex-direction:column; line-height:1.18; justify-content:center; }
.brand-title{ font-weight:700; font-size:1.05rem; color:var(--text); white-space:nowrap; }
.brand-tag{ font-size:0.68rem; color:var(--text-faint); letter-spacing:0.04em; text-transform:uppercase; font-weight:600; }

/* hamburger button: hidden on desktop, shown on mobile */
.st-key-hamburger{ display:none; }
.st-key-hamburger button{
    background:var(--surface-2) !important;
    color:var(--text) !important;
    border:1px solid var(--border) !important;
    padding:0.35rem 0.65rem !important;
    font-size:0.9rem !important;
}

/* nav links row — two possible container keys, chosen in Python based on
   whether the mobile menu is open. On desktop both are forced to a flex row
   regardless of state; on mobile only the "open" one is shown, as a column. */
.st-key-navlinks-open, .st-key-navlinks-closed{
    display:flex !important; flex-direction:row; gap:0.3rem;
    width:100%;
    padding:0.4rem; margin-bottom:1.1rem;
    background:var(--surface); border:1px solid var(--border); border-radius:var(--radius);
    flex-wrap:wrap;
    box-shadow:0 1px 2px rgba(16,24,40,0.03);
}
.st-key-navlinks-open [data-testid="stHorizontalBlock"],
.st-key-navlinks-closed [data-testid="stHorizontalBlock"]{ width:100%; }
.st-key-navlinks-open .stButton>button, .st-key-navlinks-closed .stButton>button{
    background:transparent !important;
    color:var(--text-dim) !important;
    border:1px solid transparent !important;
    font-weight:600 !important;
    font-size:0.82rem !important;
    padding:0.42rem 0.6rem !important;
    width:100%;
    white-space:nowrap !important;
    overflow:hidden;
    text-overflow:ellipsis;
    box-shadow:none !important;
}
.st-key-navlinks-open .stButton>button p, .st-key-navlinks-closed .stButton>button p{
    white-space:nowrap !important;
    overflow:hidden;
    text-overflow:ellipsis;
}
.st-key-navlinks-open .stButton>button:hover, .st-key-navlinks-closed .stButton>button:hover{
    background:var(--surface-2) !important; color:var(--text) !important;
    filter:none;
}

.nav-active .stButton>button{
    background:var(--accent-soft) !important;
    color:var(--accent) !important;
}

/* ── Responsive: small devices ── */
@media (max-width:768px){
    .block-container{ max-width:100%; padding-left:0.75rem; padding-right:0.75rem; }
    .st-key-hamburger{ display:block !important; }
    .st-key-navlinks-open{ flex-direction:column; }
    .st-key-navlinks-closed{ display:none !important; }
    .metric-tile{ margin-bottom:0.6rem; }
    .page-title{ font-size:1.35rem; }
}
</style>
""",
    unsafe_allow_html=True,
)


# ──────────────────────────────────────────────────────────────────────────
# NAV CALLBACKS
# Using on_click callbacks (rather than an explicit st.rerun() after the
# button's own natural rerun) avoids a double re-render, which is what was
# causing the page to jump/scroll on every click.
# ──────────────────────────────────────────────────────────────────────────
def _toggle_nav():
    st.session_state.nav_open = not st.session_state.nav_open


def _go_to(label):
    st.session_state.page = label
    st.session_state.nav_open = False


# ──────────────────────────────────────────────────────────────────────────
# TOP BAR: brand + hamburger
# ──────────────────────────────────────────────────────────────────────────
with st.container(key="topbar"):
    c1, c2 = st.columns([5, 1])
    with c1:
        st.markdown(
            """<div class="brand">
            <svg width="46" height="46" viewBox="0 0 34 34" xmlns="http://www.w3.org/2000/svg">
                <path d="M9 14.5L17 10L25 14.5L17 19L9 14.5Z" fill="#3966DF"/>
                <path d="M12.5 16.6V21.2C12.5 21.2 14.2 23.3 17 23.3C19.8 23.3 21.5 21.2 21.5 21.2V16.6L17 19L12.5 16.6Z" fill="#3966DF" fill-opacity="0.55"/>
                <line x1="25" y1="14.5" x2="25" y2="20" stroke="#3966DF" stroke-width="1.4" stroke-linecap="round"/>
            </svg>
            <div class="brand-text">
                <div class="brand-title">Student Management Portal</div>
                <div class="brand-tag">Campus Records</div>
            </div>
            </div>""",
            unsafe_allow_html=True,
        )
    with c2:
        with st.container(key="hamburger"):
            st.button("☰ Menu", key="hamburger_btn", use_container_width=True, on_click=_toggle_nav)


# ──────────────────────────────────────────────────────────────────────────
# NAV LINKS
# On mobile, only the "navlinks-open" container is rendered/visible once
# nav_open is True. On desktop, both possible containers are forced to a
# flex row regardless of state (see CSS above), so the menu always shows
# there and the hamburger button stays hidden.
# ──────────────────────────────────────────────────────────────────────────
NAV_ITEMS = [
    ("Overview", "✦"),
    ("Add Student", "🎓"),
    ("Add Teacher", "🧑‍🏫"),
    ("Add Grade", "📊"),
    ("Student Details", "📇"),
    ("Teacher Details", "🗂️"),
]

nav_key = "navlinks-open" if st.session_state.nav_open else "navlinks-closed"

with st.container(key=nav_key):
    cols = st.columns(len(NAV_ITEMS))
    for col, (label, icon) in zip(cols, NAV_ITEMS):
        with col:
            active = st.session_state.page == label
            st.markdown('<div class="nav-active">' if active else "<div>", unsafe_allow_html=True)
            st.button(
                f"{icon}  {label}",
                key=f"nav_{label}",
                use_container_width=True,
                on_click=_go_to,
                args=(label,),
            )
            st.markdown("</div>", unsafe_allow_html=True)

page = st.session_state.page


# ──────────────────────────────────────────────────────────────────────────
# PAGE HEADER
# ──────────────────────────────────────────────────────────────────────────
subtitles = {
    "Overview": "A snapshot of every student and teacher on record — enrollment, performance, and staffing at a glance.",
    "Add Student": "Add a new student to the roll. Roll numbers are unique — duplicates are rejected automatically.",
    "Add Teacher": "Onboard a new faculty member and assign their teaching subject.",
    "Add Grade": "Log a subject score against a student's academic record.",
    "Student Details": "Search and inspect full academic profiles for any student.",
    "Teacher Details": "Search and inspect full profiles for any teacher.",
}
st.markdown(f'<div class="page-title">{page}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">{subtitles[page]}</div>', unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────
# PAGE: OVERVIEW
# ──────────────────────────────────────────────────────────────────────────
if page == "Overview":
    students = data["student"]
    teachers = data["teacher"]

    all_avgs = [sum(s["grade"].values()) / len(s["grade"]) for s in students if s["grade"]]
    school_avg = sum(all_avgs) / len(all_avgs) if all_avgs else 0
    graded_count = sum(1 for s in students if s["grade"])

    c1, c2, c3, c4 = st.columns(4)
    tiles = [
        (c1, "Students", str(len(students)), "enrolled on record"),
        (c2, "Teachers", str(len(teachers)), "faculty members"),
        (c3, "School Average", f"{school_avg:.1f}", "across graded students"),
        (c4, "Graded", f"{graded_count}/{len(students)}" if students else "0/0", "have ≥1 grade entry"),
    ]
    for col, label, value, foot in tiles:
        with col:
            st.markdown(
                f"""<div class="metric-tile">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-foot">{foot}</div>
                </div>""",
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.6rem'></div>", unsafe_allow_html=True)
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown('<div class="section-label">Recent Students</div>', unsafe_allow_html=True)
        if not students:
            st.markdown('<div class="empty-state">No students registered yet.</div>', unsafe_allow_html=True)
        else:
            for s in students[::-1][:6]:
                initials = "".join([p[0].upper() for p in s["name"].split()[:2]]) or "?"
                avg = sum(s["grade"].values()) / len(s["grade"]) if s["grade"] else None
                avg_txt = f"{avg:.1f} avg" if avg is not None else "no grades yet"
                st.markdown(
                    f"""<div class="person-row">
                    <div style="display:flex; align-items:center;">
                        <div class="avatar">{initials}</div>
                        <div>
                            <div class="person-name">{s['name']}</div>
                            <div class="person-meta">Roll #{s['roll_no']} · Age {s['age']}</div>
                        </div>
                    </div>
                    <div class="pill">{avg_txt}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    with col_right:
        st.markdown('<div class="section-label">Faculty</div>', unsafe_allow_html=True)
        if not teachers:
            st.markdown('<div class="empty-state">No teachers registered yet.</div>', unsafe_allow_html=True)
        else:
            for t in teachers[::-1][:6]:
                initials = "".join([p[0].upper() for p in t["name"].split()[:2]]) or "?"
                st.markdown(
                    f"""<div class="person-row">
                    <div style="display:flex; align-items:center;">
                        <div class="avatar">{initials}</div>
                        <div>
                            <div class="person-name">{t['name']}</div>
                            <div class="person-meta">ID {t['emp_id']}</div>
                        </div>
                    </div>
                    <div class="pill pill-good">{t['subject']}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )


# ──────────────────────────────────────────────────────────────────────────
# PAGE: ADD STUDENT
# ──────────────────────────────────────────────────────────────────────────
elif page == "Add Student":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    with st.form("student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
        with col2:
            age = st.number_input("Age", min_value=3, max_value=100, step=1, value=15)
            roll_no = st.text_input("Roll Number")

        submitted = st.form_submit_button("Register Student →")

        if submitted:
            if not name or not email or not roll_no:
                st.error("Please fill in every field before submitting.")
            elif not validate_email(email):
                st.error("That email address doesn't look valid.")
            elif any(s["roll_no"] == roll_no for s in data["student"]):
                st.error(f"A student with roll number **{roll_no}** already exists.")
            else:
                data["student"].append(
                    {"name": name, "age": age, "email": email, "roll_no": roll_no, "grade": {}}
                )
                save(data)
                st.success(f"✓ {name} has been registered with roll number {roll_no}.")
    st.markdown("</div>", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────
# PAGE: ADD TEACHER
# ──────────────────────────────────────────────────────────────────────────
elif page == "Add Teacher":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    with st.form("teacher_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            subject = st.text_input("Subject Taught")
        with col2:
            age = st.number_input("Age", min_value=18, max_value=100, step=1, value=30)
            emp_id = st.text_input("Employee ID")

        submitted = st.form_submit_button("Register Teacher →")

        if submitted:
            if not name or not email or not subject or not emp_id:
                st.error("Please fill in every field before submitting.")
            elif not validate_email(email):
                st.error("That email address doesn't look valid.")
            elif any(t["emp_id"] == emp_id for t in data["teacher"]):
                st.error(f"A teacher with employee ID **{emp_id}** already exists.")
            else:
                data["teacher"].append(
                    {"name": name, "age": age, "email": email, "subject": subject, "emp_id": emp_id}
                )
                save(data)
                st.success(f"✓ {name} has been registered as a {subject} teacher.")
    st.markdown("</div>", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────
# PAGE: ADD GRADE
# ──────────────────────────────────────────────────────────────────────────
elif page == "Add Grade":
    if not data["student"]:
        st.markdown('<div class="empty-state">No students on record yet — register one first.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        options = {f"{s['name']} — Roll #{s['roll_no']}": s["roll_no"] for s in data["student"]}
        choice = st.selectbox("Select Student", list(options.keys()))
        roll_no = options[choice]

        with st.form("grade_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                subject = st.text_input("Subject")
            with col2:
                marks = st.number_input("Marks", min_value=0.0, max_value=100.0, step=0.5, value=75.0)
            submitted = st.form_submit_button("Add Grade →")

            if submitted:
                if not subject:
                    st.error("Please enter a subject.")
                else:
                    for s in data["student"]:
                        if s["roll_no"] == roll_no:
                            s["grade"][subject] = marks
                            save(data)
                            st.success(f"✓ Added {subject}: {marks} for {s['name']}.")
                            break
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:1.4rem'></div>", unsafe_allow_html=True)
        current = next((s for s in data["student"] if s["roll_no"] == roll_no), None)
        if current:
            st.markdown('<div class="section-label">Current Grade Sheet</div>', unsafe_allow_html=True)
            if current["grade"]:
                avg = sum(current["grade"].values()) / len(current["grade"])
                cols = st.columns(len(current["grade"]) + 1)
                for i, (subj, mk) in enumerate(current["grade"].items()):
                    with cols[i]:
                        st.markdown(
                            f"""<div class="metric-tile">
                            <div class="metric-label">{subj}</div>
                            <div class="metric-value" style="font-size:1.4rem;">{mk}</div>
                            </div>""",
                            unsafe_allow_html=True,
                        )
                with cols[-1]:
                    st.markdown(
                        f"""<div class="metric-tile" style="border-color:var(--accent);">
                        <div class="metric-label">Average</div>
                        <div class="metric-value" style="font-size:1.4rem; color:var(--accent);">{avg:.1f}</div>
                        </div>""",
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown('<div class="empty-state">No grades recorded for this student yet.</div>', unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────
# PAGE: STUDENT DETAILS
# ──────────────────────────────────────────────────────────────────────────
elif page == "Student Details":
    query = st.text_input("Search by name or roll number", key="s_search", placeholder="e.g. Aditi or 101")
    filtered = [
        s for s in data["student"]
        if query.lower() in s["name"].lower() or query in s["roll_no"]
    ] if query else data["student"]

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

    if not filtered:
        st.markdown('<div class="empty-state">No matching students.</div>', unsafe_allow_html=True)
    for s in filtered:
        avg = sum(s["grade"].values()) / len(s["grade"]) if s["grade"] else 0
        with st.expander(f"{s['name']}  ·  Roll #{s['roll_no']}"):
            c1, c2, c3 = st.columns(3)
            c1.markdown(f"**Age**\n\n{s['age']}")
            c2.markdown(f"**Email**\n\n{s['email']}")
            c3.markdown(f"**Average**\n\n{avg:.1f}")
            if s["grade"]:
                st.table({"Subject": list(s["grade"].keys()), "Marks": list(s["grade"].values())})
            else:
                st.caption("No grades recorded.")


# ──────────────────────────────────────────────────────────────────────────
# PAGE: TEACHER DETAILS
# ──────────────────────────────────────────────────────────────────────────
elif page == "Teacher Details":
    query2 = st.text_input("Search by name or employee ID", key="t_search", placeholder="e.g. Rao or T-12")
    filtered_t = [
        t for t in data["teacher"]
        if query2.lower() in t["name"].lower() or query2 in t["emp_id"]
    ] if query2 else data["teacher"]

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

    if not filtered_t:
        st.markdown('<div class="empty-state">No matching teachers.</div>', unsafe_allow_html=True)
    for t in filtered_t:
        with st.expander(f"{t['name']}  ·  {t['subject']}"):
            c1, c2, c3 = st.columns(3)
            c1.markdown(f"**Age**\n\n{t['age']}")
            c2.markdown(f"**Email**\n\n{t['email']}")
            c3.markdown(f"**Employee ID**\n\n{t['emp_id']}")