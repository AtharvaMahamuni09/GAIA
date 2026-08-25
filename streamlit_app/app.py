"""
GAIA - Streamlit frontend.

Talks to the FastAPI backend on port 8000.

Run from the `streamlit_app/` directory:
    streamlit run app.py
"""

import os
from datetime import datetime

import requests
import streamlit as st

BACKEND_URL = os.getenv("GAIA_BACKEND_URL", "http://localhost:8000")
API_BASE = f"{BACKEND_URL}/api"
TIMEOUT = 15

BACKEND_HINT = (
    "Cannot reach the backend. Start it with: "
    "`cd backend && uvicorn app.main:app --reload --port 8000`"
)

st.set_page_config(
    page_title="GAIA - AI Assessment Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =============================================================================
# STYLING
# =============================================================================
def inject_css():
    st.markdown(
        """
        <style>
          /* Hide Streamlit chrome for a cleaner product feel */
          #MainMenu, footer, header {visibility: hidden;}
          .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1180px;}

          /* Cards */
          div[data-testid="stVerticalBlockBorderWrapper"] {
              border-radius: 14px !important;
              border-color: rgba(255,255,255,0.08) !important;
              background: rgba(255,255,255,0.015);
              transition: border-color .18s ease, background .18s ease;
          }
          div[data-testid="stVerticalBlockBorderWrapper"]:hover {
              border-color: rgba(99,102,241,0.35) !important;
          }

          /* Metrics */
          div[data-testid="stMetric"] {
              background: rgba(255,255,255,0.03);
              border: 1px solid rgba(255,255,255,0.07);
              border-radius: 14px;
              padding: 1rem 1.1rem;
          }
          div[data-testid="stMetricLabel"] p {
              font-size: .78rem !important;
              letter-spacing: .04em;
              text-transform: uppercase;
              opacity: .65;
          }

          /* Tabs */
          .stTabs [data-baseweb="tab-list"] {gap: 1.6rem; border-bottom: 1px solid rgba(255,255,255,0.08);}
          .stTabs [data-baseweb="tab"] {padding: .5rem 0; font-weight: 500;}

          /* Buttons */
          .stButton button, .stFormSubmitButton button {
              border-radius: 10px;
              font-weight: 600;
              transition: transform .12s ease;
          }
          .stButton button:hover, .stFormSubmitButton button:hover {transform: translateY(-1px);}

          /* Inputs */
          .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
              border-radius: 10px !important;
          }

          /* Custom helpers */
          .gaia-hero {text-align:center; padding: 1.5rem 0 .5rem;}
          .gaia-hero h1 {font-size: 2.9rem; margin: 0; letter-spacing: -.02em; font-weight: 700;}
          .gaia-hero p {opacity:.6; margin-top:.35rem; font-size:1rem;}
          .gaia-title {font-size:1.9rem; font-weight:700; letter-spacing:-.02em; margin-bottom:.15rem;}
          .gaia-sub {opacity:.55; font-size:.95rem; margin-bottom:1.4rem;}
          .pill {
              display:inline-block; padding:.2rem .65rem; border-radius:999px;
              font-size:.72rem; font-weight:600; letter-spacing:.03em; margin-right:.4rem;
          }
          .pill-ok   {background:rgba(34,197,94,.15);  color:#4ADE80;}
          .pill-warn {background:rgba(245,158,11,.15); color:#FBBF24;}
          .pill-info {background:rgba(99,102,241,.15); color:#A5B4FC;}
          .pill-muted{background:rgba(255,255,255,.07);color:#9CA3AF;}
          .card-title {font-size:1.08rem; font-weight:650; margin-bottom:.15rem;}
          .card-meta  {font-size:.82rem; opacity:.55; margin-bottom:.6rem;}
          .card-body  {font-size:.92rem; opacity:.85; line-height:1.55;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def pill(text, kind="info"):
    return f'<span class="pill pill-{kind}">{text}</span>'


def card():
    """Bordered container that works across Streamlit versions."""
    try:
        return st.container(border=True)
    except TypeError:
        return st.container()


def fmt_date(value):
    """Render an ISO timestamp as a short readable date."""
    if not value:
        return "No due date"
    try:
        return datetime.fromisoformat(str(value).replace("Z", "")).strftime("%d %b %Y")
    except Exception:
        return str(value)[:10]


# =============================================================================
# API CLIENT
# =============================================================================
def _auth_header():
    token = st.session_state.get("access_token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def api_get(path):
    """GET an authenticated endpoint. Returns parsed JSON, or None on failure."""
    try:
        r = requests.get(f"{API_BASE}{path}", headers=_auth_header(), timeout=TIMEOUT)
        if r.status_code == 200:
            return r.json()
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        st.error(f"Request failed ({r.status_code}): {detail}")
    except requests.exceptions.ConnectionError:
        st.error(BACKEND_HINT)
    except Exception as exc:
        st.error(f"Request error: {exc}")
    return None


def api_post(path, payload, authed=True):
    """POST to an endpoint. Returns (ok, data_or_error_message)."""
    headers = _auth_header() if authed else {}
    try:
        r = requests.post(
            f"{API_BASE}{path}", json=payload, headers=headers, timeout=TIMEOUT
        )
        if r.status_code == 200:
            return True, r.json()
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        return False, detail
    except requests.exceptions.ConnectionError:
        return False, BACKEND_HINT
    except Exception as exc:
        return False, str(exc)


# =============================================================================
# LOGIN / REGISTER
# =============================================================================
def login_ui():
    _, mid, _ = st.columns([1, 1.5, 1])
    with mid:
        st.markdown(
            '<div class="gaia-hero"><h1>🎓 GAIA</h1>'
            "<p>Generative AI for Automated Assessment in Education</p></div>",
            unsafe_allow_html=True,
        )

        tab_login, tab_register = st.tabs(["Sign in", "Create account"])

        with tab_login:
            with card():
                with st.form("login_form"):
                    email = st.text_input("Email", placeholder="teacher@gaia.edu")
                    password = st.text_input("Password", type="password")
                    role = st.selectbox("Role", ["teacher", "student"])
                    submitted = st.form_submit_button(
                        "Sign in", use_container_width=True, type="primary"
                    )

                    if submitted:
                        if not email or not password:
                            st.error("Please fill in both email and password.")
                        else:
                            ok, data = api_post(
                                "/auth/login",
                                {
                                    "email": email.strip(),
                                    "password": password,
                                    "role": role,
                                },
                                authed=False,
                            )
                            if ok:
                                st.session_state.access_token = data["access_token"]
                                st.session_state.user = data["user"]
                                st.rerun()
                            else:
                                st.error(f"Login failed: {data}")

            st.caption("Demo accounts — available after running `python seed_data.py`")
            c1, c2 = st.columns(2)
            c1.code("teacher@gaia.edu\ndemo123", language=None)
            c2.code("student@gaia.edu\ndemo123", language=None)

        with tab_register:
            with card():
                with st.form("register_form"):
                    name = st.text_input("Full name")
                    email_r = st.text_input("Email", key="reg_email")
                    role_r = st.selectbox(
                        "Role", ["student", "teacher"], key="reg_role"
                    )
                    c1, c2 = st.columns(2)
                    pw1 = c1.text_input("Password", type="password", key="reg_pw1")
                    pw2 = c2.text_input("Confirm", type="password", key="reg_pw2")
                    submitted_r = st.form_submit_button(
                        "Create account", use_container_width=True, type="primary"
                    )

                    if submitted_r:
                        if not all([name, email_r, pw1]):
                            st.error("Please fill in all fields.")
                        elif pw1 != pw2:
                            st.error("Passwords do not match.")
                        elif len(pw1) < 6:
                            st.error("Password must be at least 6 characters.")
                        else:
                            ok, data = api_post(
                                "/auth/register",
                                {
                                    "name": name.strip(),
                                    "email": email_r.strip(),
                                    "password": pw1,
                                    "role": role_r,
                                },
                                authed=False,
                            )
                            if ok:
                                st.success(
                                    "Account created. Switch to **Sign in** to continue."
                                )
                                st.caption(
                                    "New accounts start with no courses — sign in as a "
                                    "demo account to see populated data."
                                )
                            else:
                                st.error(f"Registration failed: {data}")


# =============================================================================
# TEACHER DASHBOARD
# =============================================================================
def teacher_dashboard():
    st.markdown('<div class="gaia-title">Teacher dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="gaia-sub">Manage courses, assignments and review submissions.</div>',
        unsafe_allow_html=True,
    )

    stats = api_get("/teacher/dashboard/stats")
    if stats:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Courses", stats["total_courses"])
        c2.metric("Assignments", stats["total_assignments"])
        c3.metric("Submissions", stats["total_submissions"])
        c4.metric("Pending review", stats["pending_grading"])

    st.write("")
    tabs = st.tabs(["Courses", "Assignments", "Submissions", "AI tools"])

    # ---- Courses -----------------------------------------------------------
    with tabs[0]:
        courses = api_get("/teacher/courses")
        if courses:
            cols = st.columns(2)
            for i, c in enumerate(courses):
                with cols[i % 2]:
                    with card():
                        students_label = "{} students".format(c["student_count"])
                        st.markdown(
                            f'<div class="card-title">{c["name"]}</div>'
                            f'<div class="card-meta">{pill(c["code"], "info")}'
                            f'{pill(students_label, "muted")}</div>'
                            f'<div class="card-body">{c.get("description") or "No description"}</div>',
                            unsafe_allow_html=True,
                        )
        elif courses == []:
            st.info("No courses yet — create your first one below.")

        st.write("")
        with st.expander("➕ Create a new course"):
            with st.form("new_course"):
                c1, c2 = st.columns([2, 1])
                name = c1.text_input("Course name", placeholder="Machine Learning")
                code = c2.text_input("Code", placeholder="CS401")
                desc = st.text_area("Description", height=80)
                if st.form_submit_button("Create course", type="primary"):
                    if not name or not code:
                        st.error("Name and code are required.")
                    else:
                        ok, data = api_post(
                            "/teacher/courses",
                            {
                                "name": name.strip(),
                                "code": code.strip(),
                                "description": desc,
                            },
                        )
                        if ok:
                            st.success(f"Created {code}.")
                            st.rerun()
                        else:
                            st.error(f"Could not create course: {data}")

    # ---- Assignments -------------------------------------------------------
    with tabs[1]:
        assignments = api_get("/teacher/assignments")
        if assignments:
            for a in assignments:
                with card():
                    badges = pill(a["course_name"], "info")
                    if a.get("question_count"):
                        badges += pill(f'{a["question_count"]} questions', "muted")
                    badges += pill(
                        f'{a["submission_count"]} submissions', "muted"
                    )
                    st.markdown(
                        f'<div class="card-title">{a["title"]}</div>'
                        f'<div class="card-meta">{badges} · due {fmt_date(a.get("due_date"))}</div>'
                        f'<div class="card-body">{a.get("description") or ""}</div>',
                        unsafe_allow_html=True,
                    )
        elif assignments == []:
            st.info("No assignments yet — create one below.")

        st.write("")
        courses_for_pick = api_get("/teacher/courses") or []
        with st.expander("➕ Create a new assignment"):
            if not courses_for_pick:
                st.warning("Create a course first.")
            else:
                label_to_id = {
                    f'{c["code"]} — {c["name"]}': c["id"] for c in courses_for_pick
                }
                with st.form("new_assignment"):
                    title = st.text_input("Title", placeholder="AI Ethics Essay")
                    course_label = st.selectbox("Course", list(label_to_id.keys()))
                    description = st.text_area("Instructions", height=90)
                    c1, c2 = st.columns(2)
                    due = c1.date_input("Due date")
                    atype = c2.selectbox("Type", ["text", "quiz"])
                    if st.form_submit_button("Create assignment", type="primary"):
                        if not title:
                            st.error("Title is required.")
                        else:
                            ok, data = api_post(
                                "/teacher/assignments",
                                {
                                    "title": title.strip(),
                                    "description": description,
                                    "course_id": label_to_id[course_label],
                                    "due_date": f"{due.isoformat()}T23:59:00",
                                    "assignment_type": atype,
                                },
                            )
                            if ok:
                                st.success("Assignment created.")
                                st.rerun()
                            else:
                                st.error(f"Could not create assignment: {data}")

    # ---- Submissions -------------------------------------------------------
    with tabs[2]:
        subs = api_get("/teacher/submissions")
        if subs:
            for s in subs:
                with card():
                    st.markdown(
                        f'<div class="card-title">{s["assignment_title"]}</div>'
                        f'<div class="card-meta">{s["student_name"]} · {s["course_name"]} '
                        f'· {fmt_date(s.get("submitted_at"))}</div>',
                        unsafe_allow_html=True,
                    )

                    m1, m2, m3 = st.columns(3)
                    m1.metric(
                        "Score", "—" if s["ai_score"] is None else f'{s["ai_score"]}/100'
                    )
                    prob = s.get("ai_confidence")
                    m2.metric("AI likelihood", "—" if prob is None else f"{prob}%")
                    m3.metric("Flagged", "Yes" if s.get("ai_tool_detected") else "No")

                    if s.get("ai_tool_detected"):
                        st.warning(
                            "Flagged as likely AI-generated. This is a probabilistic "
                            "indicator, not proof — review manually before acting."
                        )

                    with st.expander("View submission"):
                        st.write(s.get("content_preview") or "_Empty submission_")
        elif subs == []:
            st.info("No submissions yet.")

    # ---- AI tools ----------------------------------------------------------
    with tabs[3]:
        status = api_get("/ai/health")
        if status:
            if status["openai_configured"]:
                st.markdown(
                    pill(f'OpenAI · {status["model"]}', "ok"), unsafe_allow_html=True
                )
            else:
                st.markdown(pill("Heuristic mode", "warn"), unsafe_allow_html=True)
                st.caption(
                    "No OpenAI key configured — using local linguistic analysis. "
                    "Add `OPENAI_API_KEY` to `backend/.env` to enable model-based results."
                )

        st.write("")
        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown("##### Detect AI-generated text")
            detect_text = st.text_area(
                "Paste text to analyse", height=180, key="detect_in",
                label_visibility="collapsed",
                placeholder="Paste a student submission here...",
            )
            if st.button("Analyse", key="detect_btn", type="primary"):
                if not detect_text.strip():
                    st.error("Enter some text first.")
                else:
                    ok, data = api_post("/ai/detect", {"content": detect_text})
                    if ok:
                        prob = data["probability"]
                        kind = "warn" if prob >= 60 else "ok" if prob < 30 else "info"
                        st.metric("AI likelihood", f"{prob}%")
                        st.markdown(
                            pill(f'{data["confidence"]} confidence', kind),
                            unsafe_allow_html=True,
                        )
                        st.write("")
                        for sig in data["signals"]:
                            st.markdown(f"- {sig}")
                        st.caption(data.get("disclaimer", ""))
                    else:
                        st.error(data)

        with col_b:
            st.markdown("##### Generate quiz questions")
            with st.form("gen_q"):
                topic = st.text_input("Topic", placeholder="Recursion")
                c1, c2 = st.columns(2)
                difficulty = c1.selectbox("Difficulty", ["easy", "medium", "hard"])
                count = c2.number_input("Count", 1, 10, 5)
                gen = st.form_submit_button("Generate", type="primary")

            if gen:
                if not topic.strip():
                    st.error("Enter a topic first.")
                else:
                    ok, data = api_post(
                        "/ai/generate-questions",
                        {
                            "topic": topic.strip(),
                            "difficulty": difficulty,
                            "count": int(count),
                        },
                    )
                    if ok:
                        st.caption(f'Generated via {data["method"]}')
                        for i, q in enumerate(data["questions"], 1):
                            with card():
                                st.markdown(f"**{i}. {q['question']}**")
                                for j, opt in enumerate(q["options"]):
                                    mark = "✅" if j == q["correct_index"] else "◻️"
                                    st.markdown(f"{mark} {opt}")
                                if q.get("explanation"):
                                    st.caption(q["explanation"])
                    else:
                        st.error(data)


# =============================================================================
# STUDENT DASHBOARD
# =============================================================================
def student_dashboard():
    st.markdown('<div class="gaia-title">Student dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="gaia-sub">View your assignments, submit work and track feedback.</div>',
        unsafe_allow_html=True,
    )

    assignments = api_get("/student/assignments") or []
    submissions = api_get("/student/submissions") or []
    graded = [s for s in submissions if s.get("ai_score") is not None]
    avg = round(sum(s["ai_score"] for s in graded) / len(graded)) if graded else None

    c1, c2, c3 = st.columns(3)
    c1.metric("Assignments", len(assignments))
    c2.metric("Submitted", len(submissions))
    c3.metric("Average score", "—" if avg is None else f"{avg}/100")

    st.write("")
    tabs = st.tabs(["Assignments", "My courses", "My submissions"])

    # ---- Assignments -------------------------------------------------------
    with tabs[0]:
        if assignments:
            for a in assignments:
                with card():
                    status = (
                        pill("Submitted", "ok") if a["submitted"] else pill("Pending", "warn")
                    )
                    st.markdown(
                        f'<div class="card-title">{a["title"]}</div>'
                        f'<div class="card-meta">{status}{pill(a["course_name"], "info")}'
                        f'· due {fmt_date(a.get("due_date"))}</div>'
                        f'<div class="card-body">{a.get("description") or ""}</div>',
                        unsafe_allow_html=True,
                    )

                    if a["submitted"]:
                        if a.get("score") is not None:
                            st.success(f'Graded — {a["score"]}/100')
                        else:
                            st.info("Submitted, awaiting grading.")
                    else:
                        with st.form(f"submit_{a['id']}"):
                            content = st.text_area(
                                "Your answer",
                                key=f"c_{a['id']}",
                                height=160,
                                placeholder="Write your response here...",
                            )
                            if st.form_submit_button("Submit", type="primary"):
                                if not content.strip():
                                    st.error("Please write an answer before submitting.")
                                else:
                                    ok, data = api_post(
                                        "/student/submissions",
                                        {
                                            "assignment_id": a["id"],
                                            "content": content,
                                        },
                                    )
                                    if ok:
                                        st.success(
                                            f'Submitted — scored {data["score"]}/100'
                                        )
                                        st.caption(data.get("feedback", ""))
                                        st.rerun()
                                    else:
                                        st.error(f"Submission failed: {data}")
        else:
            st.info(
                "No assignments yet — you may not be enrolled in any courses. "
                "Sign in as `student@gaia.edu` to see the seeded demo data."
            )

    # ---- Courses -----------------------------------------------------------
    with tabs[1]:
        courses = api_get("/student/courses")
        if courses:
            cols = st.columns(2)
            for i, c in enumerate(courses):
                with cols[i % 2]:
                    with card():
                        st.markdown(
                            f'<div class="card-title">{c["name"]}</div>'
                            f'<div class="card-meta">{pill(c["code"], "info")}'
                            f'{pill(c["teacher_name"], "muted")}</div>'
                            f'<div class="card-body">{c.get("description") or ""}</div>',
                            unsafe_allow_html=True,
                        )
        elif courses == []:
            st.info("You are not enrolled in any courses yet.")

    # ---- Submissions -------------------------------------------------------
    with tabs[2]:
        if submissions:
            for s in submissions:
                with card():
                    st.markdown(
                        f'<div class="card-title">{s["assignment_title"]}</div>'
                        f'<div class="card-meta">{pill(s["course_name"], "info")}'
                        f'· {fmt_date(s.get("submitted_at"))}</div>',
                        unsafe_allow_html=True,
                    )
                    if s.get("ai_score") is not None:
                        st.metric("Score", f'{s["ai_score"]}/100')
                    if s.get("ai_feedback"):
                        st.info(s["ai_feedback"])
                    with st.expander("View my answer"):
                        st.write(s.get("content") or "_Empty_")
        else:
            st.info("You have not submitted anything yet.")


# =============================================================================
# MAIN
# =============================================================================
def main():
    inject_css()

    if "access_token" not in st.session_state:
        login_ui()
        return

    user = st.session_state.user
    with st.sidebar:
        st.markdown("## 🎓 GAIA")
        st.caption("AI Assessment Platform")
        st.divider()
        st.markdown(f"**{user['name']}**")
        st.caption(user["email"])
        st.markdown(
            pill(user["role"].capitalize(), "info"), unsafe_allow_html=True
        )
        st.write("")
        st.divider()
        if st.button("Log out", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    if user["role"] == "teacher":
        teacher_dashboard()
    else:
        student_dashboard()


main()
