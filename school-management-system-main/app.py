"""Aligarh College of Engineering & Technology (ACET) — Official Academic Portal
Run: streamlit run app.py
"""
from __future__ import annotations

import hashlib
import hmac
import html
import io
import json
import secrets
import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

COLLEGE_NAME = "Aligarh College of Engineering & Technology"
COLLEGE_SHORT = "ACET Portal"

BASE = Path(__file__).resolve().parent
DB = BASE / "school_management.db"
LEGACY_FILES = [BASE / "school_data.json", BASE / "school_database.json"]

st.set_page_config(
    page_title=f"{COLLEGE_NAME} | Academic Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- Official Theme, Card Forms & Click/Hover Effects ----------------
st.markdown(
    """
<style>
:root {
  --navy: #0f172a;
  --navy-mid: #1e3a8a;
  --blue: #2563eb;
  --blue-soft: #eff6ff;
  --surface: #f8fafc;
  --card: #ffffff;
  --border: #e2e8f0;
  --text: #0f172a;
  --muted: #64748b;
  --success: #059669;
  --warning: #d97706;
  --danger: #dc2626;
}

@keyframes fadeSlideUp {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

.stApp {
  background-color: var(--surface);
}

.block-container {
  padding-top: 1.4rem;
  padding-bottom: 2.5rem;
  max-width: 1240px;
}

/* Official Hero Banner */
.hero {
  padding: 1.35rem 1.65rem;
  border-radius: 16px;
  background: linear-gradient(125deg, #0f172a 0%, #1e3a8a 55%, #2563eb 100%);
  color: #ffffff;
  margin-bottom: 1.25rem;
  box-shadow: 0 10px 26px -8px rgba(30, 58, 138, 0.35);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  animation: fadeSlideUp 0.28s ease-out;
}
.hero-tag {
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #bfdbfe;
  font-weight: 700;
  margin-bottom: 0.2rem;
}
.hero h1 {
  color: #ffffff;
  margin: 0;
  font-size: 1.7rem;
  font-weight: 700;
  line-height: 1.2;
}
.hero p {
  color: #dbeafe;
  margin: 0.3rem 0 0;
  font-size: 0.9rem;
}
.hero-badge {
  background: rgba(255, 255, 255, 0.14);
  border: 1px solid rgba(255, 255, 255, 0.24);
  padding: 0.42rem 0.85rem;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
  color: #ffffff;
  backdrop-filter: blur(6px);
}

/* Card Containers & Borders */
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--card);
  border: 1px solid var(--border) !important;
  border-radius: 14px !important;
  box-shadow: 0 2px 10px -2px rgba(15, 23, 42, 0.05);
  transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1),
              box-shadow 0.2s cubic-bezier(0.4, 0, 0.2, 1),
              border-color 0.2s ease;
  animation: fadeSlideUp 0.25s ease-out;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  box-shadow: 0 10px 24px -6px rgba(15, 23, 42, 0.09);
  border-color: #cbd5e1 !important;
}

/* Card Title Strip */
.card-head {
  padding-bottom: 0.65rem;
  margin-bottom: 0.85rem;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}
.card-head-title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--text);
  margin: 0;
}
.card-head-sub {
  font-size: 0.78rem;
  color: var(--muted);
  margin: 0.12rem 0 0;
}
.card-pill {
  font-size: 0.72rem;
  font-weight: 600;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  background: var(--blue-soft);
  color: var(--blue);
  border: 1px solid #bfdbfe;
  white-space: nowrap;
}

/* KPI Metric Cards */
div[data-testid="stMetric"] {
  background: var(--card);
  border: 1px solid var(--border);
  border-top: 3px solid var(--blue);
  padding: 0.95rem 1.05rem;
  border-radius: 14px;
  box-shadow: 0 2px 8px -2px rgba(15, 23, 42, 0.05);
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
  animation: fadeSlideUp 0.25s ease-out;
}
div[data-testid="stMetric"]:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 22px -6px rgba(37, 99, 235, 0.16);
}
div[data-testid="stMetric"] label {
  font-weight: 600 !important;
  color: var(--muted) !important;
}

/* Official Input Boxes inside Cards */
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
div[data-testid="stTextArea"] textarea {
  border-radius: 9px !important;
  border: 1px solid #cbd5e1 !important;
  background-color: #f8fafc !important;
  transition: border-color 0.18s ease, box-shadow 0.18s ease, background-color 0.18s ease !important;
  font-size: 0.9rem !important;
}
div[data-testid="stTextInput"] input:focus,
div[data-testid="stNumberInput"] input:focus,
div[data-testid="stDateInput"] input:focus,
div[data-testid="stTextArea"] textarea:focus {
  background-color: #ffffff !important;
  border-color: var(--blue) !important;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.16) !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within {
  background-color: #ffffff !important;
  border-color: var(--blue) !important;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.16) !important;
}

/* Forms inside cards: remove extra double-border clutter */
div[data-testid="stForm"] {
  border: none !important;
  padding: 0 !important;
  background: transparent !important;
}

/* Buttons with Tactile Click & Hover Effects */
.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
  border-radius: 9px !important;
  font-weight: 600 !important;
  border: 1px solid #cbd5e1 !important;
  transition: transform 0.12s cubic-bezier(0.4, 0, 0.2, 1),
              box-shadow 0.18s ease,
              background-color 0.18s ease,
              border-color 0.18s ease !important;
}
.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 14px -4px rgba(37, 99, 235, 0.24);
}
.stButton > button:active,
.stFormSubmitButton > button:active,
.stDownloadButton > button:active {
  transform: scale(0.96) !important;
  box-shadow: 0 2px 6px -2px rgba(15, 23, 42, 0.25) !important;
}
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"],
.stFormSubmitButton > button {
  background: linear-gradient(135deg, #1e3a8a, #2563eb) !important;
  color: #ffffff !important;
  border-color: transparent !important;
}

/* Tabs & Expanders */
button[data-baseweb="tab"] {
  border-radius: 8px 8px 0 0 !important;
  font-weight: 600 !important;
  transition: background-color 0.15s ease, color 0.15s ease !important;
}
button[data-baseweb="tab"]:active {
  transform: scale(0.97);
}
details[data-testid="stExpander"] {
  background: var(--card);
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
  box-shadow: 0 1px 6px rgba(15, 23, 42, 0.04);
  transition: box-shadow 0.18s ease, border-color 0.18s ease;
}
details[data-testid="stExpander"]:hover {
  border-color: #cbd5e1 !important;
  box-shadow: 0 6px 16px -6px rgba(15, 23, 42, 0.08);
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
  background: #ffffff;
  border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
  padding: 0.48rem 0.72rem;
  border-radius: 9px;
  margin-bottom: 0.2rem;
  border: 1px solid transparent;
  transition: background-color 0.15s ease, transform 0.1s ease, border-color 0.15s ease;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
  background: #f1f5f9;
  border-color: #e2e8f0;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:active {
  transform: scale(0.98);
}

/* Profile Card Grid & Status Badges */
.profile-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 0.75rem;
}
.profile-tile {
  padding: 0.85rem 1rem;
  border-radius: 10px;
  background: #f8fafc;
  border: 1px solid var(--border);
  transition: transform 0.15s ease, border-color 0.15s ease;
}
.profile-tile:hover {
  transform: translateY(-2px);
  border-color: #93c5fd;
}
.profile-tile-label {
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.profile-tile-value {
  font-size: 0.96rem;
  font-weight: 700;
  color: var(--text);
  margin-top: 0.25rem;
  word-break: break-word;
}
.grade-preview-bar {
  padding: 0.65rem 0.9rem;
  border-radius: 10px;
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.86rem;
  margin: 0.5rem 0 0.75rem;
}
.sidebar-user-card {
  padding: 0.75rem 0.85rem;
  border-radius: 12px;
  background: #f8fafc;
  border: 1px solid var(--border);
  margin-bottom: 0.5rem;
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------- Database and safe legacy migration ----------------
def connect():
    c = sqlite3.connect(DB, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c


def pw_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310000)
    return salt.hex() + "$" + digest.hex()


def pw_ok(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
        test = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 310000).hex()
        return hmac.compare_digest(test, digest)
    except Exception:
        return False


def _int(v):
    try:
        return int(v)
    except (ValueError, TypeError):
        return None


def init_db():
    with connect() as c:
        c.executescript(
            """
        CREATE TABLE IF NOT EXISTS admins(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS classes(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS subjects(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER, email TEXT, roll_no TEXT UNIQUE NOT NULL, class_id INTEGER, password_hash TEXT, active INTEGER DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(class_id) REFERENCES classes(id));
        CREATE TABLE IF NOT EXISTS teachers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER, email TEXT, subject TEXT, emp_id TEXT UNIQUE NOT NULL, password_hash TEXT, status TEXT NOT NULL DEFAULT 'pending', active INTEGER DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS marks(id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL, subject_id INTEGER NOT NULL, marks REAL NOT NULL CHECK(marks>=0), max_marks REAL NOT NULL DEFAULT 100 CHECK(max_marks>0), updated_by TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(student_id,subject_id), FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE, FOREIGN KEY(subject_id) REFERENCES subjects(id));
        CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL, attendance_date TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('Present','Absent','Leave')), marked_by TEXT, UNIQUE(student_id,attendance_date), FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY, actor TEXT, action TEXT, details TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS user_sessions(token TEXT PRIMARY KEY, user_role TEXT NOT NULL, user_id INTEGER NOT NULL, user_name TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """
        )
        # Migrate both legacy files once, without modifying or deleting originals.
        for file in LEGACY_FILES:
            if not file.exists():
                continue
            try:
                raw = json.loads(file.read_text(encoding="utf-8"))
            except Exception:
                continue
            for s in raw.get("students", []):
                roll = str(s.get("roll_no", "")).strip()
                name = str(s.get("name", "")).strip()
                if not roll or not name:
                    continue
                c.execute(
                    "INSERT OR IGNORE INTO students(name,age,email,roll_no) VALUES(?,?,?,?)",
                    (name, _int(s.get("age")), s.get("email", ""), roll),
                )
                row = c.execute("SELECT id FROM students WHERE roll_no=?", (roll,)).fetchone()
                grades = s.get("grades", s.get("grade", {})) or {}
                for sub, val in grades.items():
                    try:
                        score = float(val)
                        c.execute("INSERT OR IGNORE INTO subjects(name) VALUES(?)", (str(sub),))
                        sid = c.execute("SELECT id FROM subjects WHERE name=?", (str(sub),)).fetchone()[0]
                        c.execute(
                            "INSERT OR IGNORE INTO marks(student_id,subject_id,marks,max_marks,updated_by) VALUES(?,?,?,?,?)",
                            (row[0], sid, score, 100, "Legacy import"),
                        )
                    except (ValueError, TypeError):
                        pass
            for t in raw.get("teachers", []):
                emp = str(t.get("emp_id", "")).strip()
                name = str(t.get("name", "")).strip()
                if not emp or not name:
                    continue
                c.execute(
                    "INSERT OR IGNORE INTO teachers(name,age,email,subject,emp_id,status,active) VALUES(?,?,?,?,?,'pending',0)",
                    (name, _int(t.get("age")), t.get("email", ""), t.get("subject", ""), emp),
                )
                sub = str(t.get("subject", "")).strip()
                if sub:
                    c.execute("INSERT OR IGNORE INTO subjects(name) VALUES(?)", (sub,))


init_db()


def log(actor, action, details=""):
    with connect() as c:
        c.execute("INSERT INTO activity(actor,action,details) VALUES(?,?,?)", (actor, action, details))
        c.commit()


def q(sql, args=()):
    with connect() as c:
        return [dict(r) for r in c.execute(sql, args).fetchall()]


def one(sql, args=()):
    with connect() as c:
        row = c.execute(sql, args).fetchone()
        return dict(row) if row else None


def run(sql, args=()):
    with connect() as c:
        cur = c.execute(sql, args)
        c.commit()
        return cur.lastrowid


def grade(pct):
    if pct >= 90:
        return "A+"
    if pct >= 80:
        return "A"
    if pct >= 70:
        return "B"
    if pct >= 60:
        return "C"
    if pct >= 50:
        return "D"
    if pct >= 33:
        return "E"
    return "F"


def header(title, subtitle="", tag=COLLEGE_NAME, badge=None):
    badge_html = f'<div class="hero-badge">{html.escape(badge)}</div>' if badge else ""
    st.markdown(
        f"""
        <div class="hero">
          <div>
            <div class="hero-tag">{html.escape(tag)}</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
          </div>
          {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def card_header(title, subtitle="", pill=None):
    pill_html = f'<span class="card-pill">{html.escape(pill)}</span>' if pill else ""
    sub_html = f'<p class="card-head-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="card-head">
          <div>
            <div class="card-head-title">{html.escape(title)}</div>
            {sub_html}
          </div>
          {pill_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_profile_card(title, subtitle, fields):
    with st.container(border=True):
        card_header(title, subtitle, "Verified Record")
        tiles = "".join(
            f"""
            <div class="profile-tile">
              <div class="profile-tile-label">{html.escape(str(label))}</div>
              <div class="profile-tile-value">{html.escape(str(val if val not in (None, '') else '—'))}</div>
            </div>
            """
            for label, val in fields
        )
        st.markdown(f'<div class="profile-grid">{tiles}</div>', unsafe_allow_html=True)


def student_summary(student_id):
    rows = q(
        "SELECT s.name subject,m.marks,m.max_marks FROM marks m JOIN subjects s ON s.id=m.subject_id WHERE m.student_id=? ORDER BY s.name",
        (student_id,),
    )
    total = sum(r["marks"] for r in rows)
    maximum = sum(r["max_marks"] for r in rows)
    pct = (total / maximum * 100) if maximum else 0
    return rows, total, maximum, pct


def create_session(role: str, user_id: int, user_name: str, remember: bool = True):
    st.session_state.update(user_role=role, user_id=user_id, user_name=user_name)
    if remember:
        token = secrets.token_urlsafe(32)
        run(
            "INSERT INTO user_sessions(token,user_role,user_id,user_name) VALUES(?,?,?,?)",
            (token, role, int(user_id), str(user_name)),
        )
        st.query_params["sid"] = token


def restore_session():
    if "user_role" in st.session_state:
        return
    token = st.query_params.get("sid")
    if not token:
        return
    sess = one("SELECT * FROM user_sessions WHERE token=?", (token,))
    if not sess:
        st.query_params.pop("sid", None)
        return
    r, uid = sess["user_role"], sess["user_id"]
    valid = False
    if r == "admin":
        valid = bool(one("SELECT id FROM admins WHERE id=?", (uid,)))
    elif r == "teacher":
        valid = bool(one("SELECT id FROM teachers WHERE id=? AND status='approved' AND active=1", (uid,)))
    elif r == "student":
        valid = bool(one("SELECT id FROM students WHERE id=? AND active=1", (uid,)))
    if valid:
        st.session_state.update(user_role=r, user_id=uid, user_name=sess["user_name"])
    else:
        run("DELETE FROM user_sessions WHERE token=?", (token,))
        st.query_params.pop("sid", None)


def logout():
    token = st.query_params.get("sid")
    if token:
        run("DELETE FROM user_sessions WHERE token=?", (token,))
        st.query_params.pop("sid", None)
    for k in ["user_role", "user_id", "user_name", "username", "nav_page", "nav_role"]:
        st.session_state.pop(k, None)
    st.rerun()


def navigate_to(page_name: str):
    st.session_state["nav_page"] = page_name
    st.rerun()


# ---------------- First-run Admin setup ----------------
admin_count = one("SELECT COUNT(*) n FROM admins")["n"]
if admin_count == 0:
    header(
        "🔐 Admin Setup",
        f"Create your administrator account to initialize the {COLLEGE_NAME} portal",
        f"{COLLEGE_NAME} · Setup",
    )
    _, center, _ = st.columns([1.1, 1.8, 1.1])
    with center:
        with st.container(border=True):
            card_header("Administrator Account", "Credentials are stored securely using PBKDF2-HMAC-SHA256", "Setup")
            st.info("Choose your own Admin username and password (minimum 8 characters).")
            with st.form("first_admin"):
                username = st.text_input("Admin Username", placeholder="e.g. admin_principal")
                c1, c2 = st.columns(2)
                p1 = c1.text_input("Create Password", type="password", placeholder="Min 8 characters")
                p2 = c2.text_input("Confirm Password", type="password", placeholder="Re-enter password")
                ok = st.form_submit_button("Create Admin Account", use_container_width=True)
                if ok:
                    if not username.strip() or len(p1) < 8:
                        st.error("Username is required and password must be at least 8 characters.")
                    elif p1 != p2:
                        st.error("Passwords do not match.")
                    else:
                        run("INSERT INTO admins(username,password_hash) VALUES(?,?)", (username.strip(), pw_hash(p1)))
                        st.toast("Admin account created!", icon="✅")
                        st.success("Admin account created. Please log in.")
                        st.rerun()
    st.stop()


# ---------------- Authentication (Centered Official Card) ----------------
restore_session()
if "user_role" not in st.session_state:
    header(
        f"🎓 {COLLEGE_NAME}",
        "Official Academic Portal — Students, Faculty & Administration",
        "ACET Institutional Portal",
        f"Today: {date.today().strftime('%d %b %Y')}",
    )
    _, center, _ = st.columns([1.05, 1.9, 1.05])
    with center:
        with st.container(border=True):
            card_header("Portal Sign In", f"Sign in to {COLLEGE_SHORT} using your role credentials", "Secure Access")
            tab1, tab2, tab3 = st.tabs(["🎓 Student", "👩‍🏫 Faculty / Teacher", "🛡️ Admin"])
            with tab1:
                with st.form("student_login"):
                    roll = st.text_input("Student Roll Number", placeholder="e.g. 101")
                    password = st.text_input("Password", type="password", placeholder="Enter your password")
                    remember_stu = st.checkbox("Keep me signed in (Auto-save session)", value=True)
                    submit = st.form_submit_button("Sign In as Student", use_container_width=True)
                    if submit:
                        r = one("SELECT * FROM students WHERE roll_no=? AND active=1", (roll.strip(),))
                        if r and r["password_hash"] and pw_ok(password, r["password_hash"]):
                            create_session("student", r["id"], r["name"], remember=remember_stu)
                            st.toast(f"Welcome back, {r['name']}!", icon="🎓")
                            st.rerun()
                        else:
                            st.error("Invalid login, or student login has not been activated by Admin.")

            with tab2:
                with st.form("teacher_login"):
                    emp = st.text_input("Employee ID", placeholder="e.g. EMP-101")
                    password = st.text_input("Password", type="password", placeholder="Enter your password")
                    remember_tr = st.checkbox("Keep me signed in (Auto-save session)", value=True)
                    submit = st.form_submit_button("Sign In as Teacher", use_container_width=True)
                    if submit:
                        r = one("SELECT * FROM teachers WHERE emp_id=? AND status='approved' AND active=1", (emp.strip(),))
                        if r and r["password_hash"] and pw_ok(password, r["password_hash"]):
                            create_session("teacher", r["id"], r["name"], remember=remember_tr)
                            st.toast(f"Welcome, {r['name']}!", icon="👩‍🏫")
                            st.rerun()
                        else:
                            st.error("Invalid login, or your registration is awaiting Admin approval.")
                st.caption("New teacher? Register below — Admin approval is required before sign-in.")
                tr_flash = st.session_state.pop("tr_flash", None)
                if tr_flash:
                    st.success(tr_flash)
                tr_gen = st.session_state.get("tr_gen", 0)
                with st.expander("📝 New Teacher Registration", expanded=bool(tr_flash)):
                    with st.form(f"teacher_register_{tr_gen}"):
                        r1, r2 = st.columns(2)
                        name = r1.text_input("Full Name", key=f"tr_name_{tr_gen}", placeholder="Dr. Neha Kapoor")
                        empid = r2.text_input("Employee ID", key=f"tr_emp_{tr_gen}", placeholder="EMP-204")
                        r3, r4 = st.columns(2)
                        email = r3.text_input("Email", key=f"tr_email_{tr_gen}", placeholder="faculty@acet.ac.in")
                        age = r4.number_input("Age", min_value=18, max_value=100, value=25, key=f"tr_age_{tr_gen}")
                        subject = st.text_input("Main Subject / Department", key=f"tr_subject_{tr_gen}", placeholder="Computer Science / Data Structures")
                        r5, r6 = st.columns(2)
                        p = r5.text_input("Create Password", type="password", key=f"tr_pw_{tr_gen}")
                        p2 = r6.text_input("Confirm Password", type="password", key=f"tr_pw2_{tr_gen}")
                        submit = st.form_submit_button("Submit Registration", use_container_width=True)
                        if submit:
                            if not all([name.strip(), empid.strip(), email.strip(), subject.strip(), p]):
                                st.error("Please fill all fields.")
                            elif "@" not in email or "." not in email:
                                st.error("Enter a valid email.")
                            elif len(p) < 8:
                                st.error("Password must be at least 8 characters.")
                            elif p != p2:
                                st.error("Passwords do not match.")
                            elif one("SELECT id FROM teachers WHERE emp_id=?", (empid.strip(),)):
                                st.error("This Employee ID is already registered.")
                            else:
                                run(
                                    "INSERT INTO teachers(name,age,email,subject,emp_id,password_hash,status,active) VALUES(?,?,?,?,?,?, 'pending',0)",
                                    (name.strip(), int(age), email.strip(), subject.strip(), empid.strip(), pw_hash(p)),
                                )
                                log(empid.strip(), "Teacher registration", "Awaiting Admin approval")
                                st.session_state["tr_gen"] = tr_gen + 1
                                st.session_state["tr_flash"] = (
                                    f"Request sent to Admin! Employee ID '{empid.strip()}' aur aapka password auto-save ho gaya hai. "
                                    "Admin approve karte hi aap sign in kar sakte hain."
                                )
                                st.toast("Request sent to Admin! Form cleared.", icon="📩")
                                st.rerun()

            with tab3:
                with st.form("admin_login"):
                    username = st.text_input("Admin Username", placeholder="Enter admin username")
                    password = st.text_input("Password", type="password", placeholder="Enter password")
                    remember_adm = st.checkbox("Keep me signed in (Auto-save session)", value=True)
                    submit = st.form_submit_button("Sign In as Admin", use_container_width=True)
                    if submit:
                        r = one("SELECT * FROM admins WHERE username=?", (username.strip(),))
                        if r and pw_ok(password, r["password_hash"]):
                            create_session("admin", r["id"], r["username"], remember=remember_adm)
                            st.toast("Admin session started.", icon="🛡️")
                            st.rerun()
                        else:
                            st.error("Incorrect Admin username or password.")
    st.stop()


# ---------------- Sidebar Navigation ----------------
role = st.session_state.user_role
NAV_ITEMS = {
    "admin": [
        "Overview",
        "Students",
        "Faculty & Approvals",
        "Branches & Subjects",
        "Academic Records",
        "Attendance",
        "Reports & Export",
        "Activity Log",
    ],
    "teacher": [
        "Faculty Overview",
        "Student Directory",
        "Enter Marks",
        "Manage Attendance",
        "My Profile",
    ],
    "student": [
        "My Dashboard",
        "My Results",
        "My Attendance",
        "My Profile",
    ],
}

options = NAV_ITEMS.get(role, NAV_ITEMS["student"])
if st.session_state.get("nav_role") != role or st.session_state.get("nav_page") not in options:
    st.session_state["nav_role"] = role
    st.session_state["nav_page"] = options[0]

with st.sidebar:
    st.markdown(f"## 🎓 {COLLEGE_SHORT}")
    st.caption(COLLEGE_NAME)
    st.markdown(
        f"""
        <div class="sidebar-user-card">
          <div style="font-size:0.88rem;font-weight:700;color:#0f172a;">{html.escape(str(st.session_state.user_name))}</div>
          <div style="font-size:0.76rem;color:#64748b;margin-top:0.15rem;">Role: <b>{html.escape(role.title())}</b> · Active</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    page = st.radio("Navigation", options, key="nav_page")
    st.divider()
    if st.button("🔒 Logout", use_container_width=True):
        logout()


# =============================== ADMIN ====================================
if role == "admin":
    if page == "Overview":
        pending_count = one("SELECT COUNT(*) n FROM teachers WHERE status='pending'")["n"]
        header(
            "Admin Dashboard",
            "Complete college operations, admissions, faculty approvals and academic stats at a glance",
            f"{COLLEGE_NAME} · Control Center",
            f"Pending Approvals: {pending_count}",
        )
        a, b, c, d = st.columns(4)
        a.metric("Total Students", one("SELECT COUNT(*) n FROM students")["n"])
        b.metric("Approved Faculty", one("SELECT COUNT(*) n FROM teachers WHERE status='approved' AND active=1")["n"])
        c.metric("Pending Approvals", pending_count)
        d.metric("Subjects", one("SELECT COUNT(*) n FROM subjects")["n"])

        # Quick Actions Bar
        q1, q2, q3, q4 = st.columns(4)
        if q1.button("➕ Manage Students", use_container_width=True):
            navigate_to("Students")
        if q2.button("👩‍🏫 Faculty Approvals", use_container_width=True):
            navigate_to("Faculty & Approvals")
        if q3.button("🏫 Branches & Subjects", use_container_width=True):
            navigate_to("Branches & Subjects")
        if q4.button("📥 Reports & Export", use_container_width=True):
            navigate_to("Reports & Export")

        left, right = st.columns([1.35, 1])
        with left:
            with st.container(border=True):
                card_header("Recently Added Students", "Latest 8 student admissions", "Directory")
                rows = q(
                    "SELECT s.name Name, s.roll_no 'Roll No', COALESCE(cl.name,'—') Class, s.email Email FROM students s LEFT JOIN classes cl ON cl.id=s.class_id ORDER BY s.id DESC LIMIT 8"
                )
                if rows:
                    st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True, hide_index=True)
                else:
                    st.info("No student records yet.")

            with st.container(border=True):
                card_header("Branch / Batch Strength", "Enrollment distribution across courses & batches", "Analytics")
                dist = q(
                    "SELECT COALESCE(cl.name, 'Unassigned') class_name, COUNT(s.id) total FROM students s LEFT JOIN classes cl ON cl.id=s.class_id GROUP BY COALESCE(cl.name, 'Unassigned') ORDER BY total DESC"
                )
                if dist:
                    dist_df = pd.DataFrame([dict(r) for r in dist]).set_index("class_name")
                    st.bar_chart(dist_df, height=210)
                else:
                    st.caption("Add students and branches/batches to see enrollment distribution.")

        with right:
            with st.container(border=True):
                card_header("Teacher Approval Queue", "Approve or reject pending registrations", f"{pending_count} Pending")
                pending = q("SELECT * FROM teachers WHERE status='pending' ORDER BY id LIMIT 4")
                if not pending:
                    st.success("All teacher registrations are up to date.")
                for t in pending:
                    with st.container(border=True):
                        st.markdown(f"**{t['name']}** · `{t['emp_id']}`")
                        st.caption(f"{t['subject']} · {t['email']}")
                        b1, b2 = st.columns(2)
                        if b1.button("✓ Approve", key=f"ov_app_{t['id']}", use_container_width=True, type="primary"):
                            run("UPDATE teachers SET status='approved',active=1 WHERE id=?", (t["id"],))
                            log(st.session_state.user_name, "Approve teacher", t["emp_id"])
                            st.toast(f"Approved {t['name']}", icon="✅")
                            st.rerun()
                        if b2.button("✕ Reject", key=f"ov_rej_{t['id']}", use_container_width=True):
                            run("UPDATE teachers SET status='rejected',active=0 WHERE id=?", (t["id"],))
                            log(st.session_state.user_name, "Reject teacher", t["emp_id"])
                            st.toast(f"Rejected {t['name']}", icon="⚠️")
                            st.rerun()

            with st.container(border=True):
                card_header("Recent Activity", "Latest audit trail entries", "Live Log")
                acts = q("SELECT actor, action, details FROM activity ORDER BY id DESC LIMIT 5")
                if acts:
                    for act in acts:
                        st.markdown(f"- **{act['actor']}** — {act['action']} `{act['details']}`")
                else:
                    st.caption("No activity logged yet.")

    elif page == "Students":
        header("Student Management", "Create, filter, update, activate and remove student accounts", "Admissions & Directory")
        classes = q("SELECT id,name FROM classes ORDER BY name")

        c_form, c_filter = st.columns([1.35, 1])
        with c_form:
            with st.container(border=True):
                card_header("Add New Student", "Official admission & student portal account", "Admission Form")
                stu_flash = st.session_state.pop("stu_flash", None)
                if stu_flash:
                    st.success(stu_flash)
                stu_gen = st.session_state.get("stu_gen", 0)
                with st.form(f"add_student_{stu_gen}"):
                    x, y = st.columns(2)
                    name = x.text_input("Full Name *", key=f"stu_nm_{stu_gen}", placeholder="e.g. Aarav Sharma")
                    roll = y.text_input("Student ID / Roll Number *", key=f"stu_rl_{stu_gen}", placeholder="e.g. STU-101")
                    x2, y2 = st.columns([1, 2])
                    age = x2.number_input("Age", min_value=3, max_value=100, value=15, key=f"stu_ag_{stu_gen}")
                    email = y2.text_input("Email Address", key=f"stu_em_{stu_gen}", placeholder="student@acet.ac.in")
                    x3, y3 = st.columns(2)
                    cls = x3.selectbox("Branch / Batch", ["— Select branch/batch —"] + [f"{r['id']} | {r['name']}" for r in classes], key=f"stu_cl_{stu_gen}")
                    pw = y3.text_input("Initial Password (min 8 chars) *", type="password", key=f"stu_pw_{stu_gen}", placeholder="Min 8 characters")
                    submit = st.form_submit_button("✓ Create Student Record", use_container_width=True)
                    if submit:
                        if not name.strip() or not roll.strip() or len(pw) < 8:
                            st.error("Name, Roll Number and an 8+ character password are required.")
                        elif one("SELECT id FROM students WHERE roll_no=?", (roll.strip(),)):
                            st.error("Student ID already exists.")
                        else:
                            cid = int(cls.split(" | ")[0]) if cls != "— Select branch/batch —" else None
                            run(
                                "INSERT INTO students(name,age,email,roll_no,class_id,password_hash) VALUES(?,?,?,?,?,?)",
                                (name.strip(), int(age), email.strip(), roll.strip(), cid, pw_hash(pw)),
                            )
                            log(st.session_state.user_name, "Add student", roll.strip())
                            st.session_state["stu_gen"] = stu_gen + 1
                            st.session_state["stu_flash"] = f"Student '{name.strip()}' ({roll.strip()}) aur password safely save ho gaya hai."
                            st.toast(f"Student {name.strip()} added!", icon="🎓")
                            st.rerun()

        with c_filter:
            with st.container(border=True):
                card_header("Search & Filter Directory", "Find students by name, roll no or class", "Filter Card")
                search = st.text_input("Search Name or Roll Number", placeholder="Type name or roll no...")
                cls_filter = st.selectbox("Filter by Branch / Batch", ["All Branches"] + [r["name"] for r in classes])
                status_filter = st.selectbox("Account Status", ["All", "Active Only", "Inactive Only"])
                total_stu = one("SELECT COUNT(*) n FROM students")["n"]
                active_stu = one("SELECT COUNT(*) n FROM students WHERE active=1")["n"]
                st.caption(f"Showing from **{total_stu}** total students (**{active_stu}** active).")

        sql = "SELECT s.*, COALESCE(cl.name,'—') class_name FROM students s LEFT JOIN classes cl ON cl.id=s.class_id WHERE (s.name LIKE ? OR s.roll_no LIKE ?)"
        params = [f"%{search}%", f"%{search}%"]
        if cls_filter != "All Branches":
            sql += " AND cl.name = ?"
            params.append(cls_filter)
        if status_filter == "Active Only":
            sql += " AND s.active = 1"
        elif status_filter == "Inactive Only":
            sql += " AND s.active = 0"
        sql += " ORDER BY s.name"
        rows = q(sql, tuple(params))

        st.markdown(f"#### Student Records ({len(rows)})")
        if not rows:
            st.info("No matching student records found.")
        for r in rows:
            status_tag = "Active" if r["active"] else "Inactive"
            with st.expander(f"🎓 {r['name']} · Roll: {r['roll_no']} · Class: {r['class_name']} · [{status_tag}]"):
                with st.form(f"edit_student_{r['id']}"):
                    x, y = st.columns(2)
                    nm = x.text_input("Name", r["name"])
                    em = y.text_input("Email", r["email"] or "")
                    x2, y2 = st.columns([1, 2])
                    ag = x2.number_input("Age", 3, 100, value=r["age"] or 15)
                    opts = ["— No class —"] + [f"{v['id']} | {v['name']}" for v in classes]
                    default = next((f"{v['id']} | {v['name']}" for v in classes if v["id"] == r["class_id"]), opts[0])
                    clsel = y2.selectbox("Class", opts, index=opts.index(default))
                    x3, y3 = st.columns([1, 2])
                    active = x3.checkbox("Account Active", bool(r["active"]))
                    newpw = y3.text_input("Reset Password (leave blank to keep)", type="password")
                    save = st.form_submit_button("💾 Save Changes", use_container_width=True)
                    if save:
                        cid = int(clsel.split(" | ")[0]) if clsel != "— No class —" else None
                        if newpw and len(newpw) < 8:
                            st.error("New password must be at least 8 characters.")
                        else:
                            if newpw:
                                run(
                                    "UPDATE students SET name=?,email=?,age=?,class_id=?,active=?,password_hash=? WHERE id=?",
                                    (nm.strip(), em.strip(), int(ag), cid, int(active), pw_hash(newpw), r["id"]),
                                )
                            else:
                                run(
                                    "UPDATE students SET name=?,email=?,age=?,class_id=?,active=? WHERE id=?",
                                    (nm.strip(), em.strip(), int(ag), cid, int(active), r["id"]),
                                )
                            log(st.session_state.user_name, "Update student", r["roll_no"])
                            st.toast(f"Updated {nm.strip()}", icon="✅")
                            st.rerun()
                if st.button("🗑️ Delete Student", key=f"delstudent{r['id']}"):
                    run("DELETE FROM students WHERE id=?", (r["id"],))
                    log(st.session_state.user_name, "Delete student", r["roll_no"])
                    st.toast("Student deleted.", icon="🗑️")
                    st.rerun()

    elif page == "Faculty & Approvals":
        header("Faculty Management", f"Review registrations, manage accounts and create faculty IDs — {COLLEGE_NAME}", f"{COLLEGE_NAME} · Staff")
        left, right = st.columns([1.2, 1])

        with left:
            with st.container(border=True):
                pending = q("SELECT * FROM teachers WHERE status='pending' ORDER BY id")
                card_header("Pending Registrations", "Teachers waiting for Admin approval", f"{len(pending)} Pending")
                if not pending:
                    st.info("No pending teacher registrations.")
                for t in pending:
                    with st.container(border=True):
                        st.markdown(f"**{t['name']}** · Employee ID: `{t['emp_id']}`")
                        st.caption(f"Subject: {t['subject']} · Email: {t['email']} · Age: {t['age'] or '—'}")
                        x, y = st.columns(2)
                        if x.button("✓ Approve & Activate", key=f"approve{t['id']}", use_container_width=True, type="primary"):
                            run("UPDATE teachers SET status='approved',active=1 WHERE id=?", (t["id"],))
                            log(st.session_state.user_name, "Approve teacher", t["emp_id"])
                            st.toast(f"Approved {t['name']}", icon="✅")
                            st.rerun()
                        if y.button("✕ Reject Registration", key=f"reject{t['id']}", use_container_width=True):
                            run("UPDATE teachers SET status='rejected',active=0 WHERE id=?", (t["id"],))
                            log(st.session_state.user_name, "Reject teacher", t["emp_id"])
                            st.toast(f"Rejected {t['name']}", icon="⚠️")
                            st.rerun()

        with right:
            with st.container(border=True):
                card_header("Create Approved Teacher", "Directly onboard a staff member", "Staff Card")
                ct_flash = st.session_state.pop("ct_flash", None)
                if ct_flash:
                    st.success(ct_flash)
                ct_gen = st.session_state.get("ct_gen", 0)
                with st.form(f"admin_create_teacher_{ct_gen}"):
                    c1, c2 = st.columns(2)
                    nm = c1.text_input("Teacher Name", key=f"ct_nm_{ct_gen}", placeholder="Prof. Vikram Singh")
                    empid = c2.text_input("Employee ID", key=f"ct_id_{ct_gen}", placeholder="EMP-205")
                    c3, c4 = st.columns(2)
                    em = c3.text_input("Email", key=f"ct_em_{ct_gen}", placeholder="faculty@acet.ac.in")
                    sub = c4.text_input("Subject / Department", key=f"ct_sb_{ct_gen}", placeholder="Computer Science")
                    c5, c6 = st.columns([1, 2])
                    age = c5.number_input("Age", 18, 100, 30, key=f"ct_ag_{ct_gen}")
                    pw = c6.text_input("Temp Password (min 8)", type="password", key=f"ct_pw_{ct_gen}")
                    submit = st.form_submit_button("✓ Create Approved Teacher", use_container_width=True)
                    if submit:
                        if not all([nm.strip(), empid.strip(), em.strip(), sub.strip()]) or len(pw) < 8:
                            st.error("Fill all fields and use an 8+ character password.")
                        elif one("SELECT id FROM teachers WHERE emp_id=?", (empid.strip(),)):
                            st.error("Employee ID already exists.")
                        else:
                            run(
                                "INSERT INTO teachers(name,age,email,subject,emp_id,password_hash,status,active) VALUES(?,?,?,?,?,?, 'approved',1)",
                                (nm.strip(), int(age), em.strip(), sub.strip(), empid.strip(), pw_hash(pw)),
                            )
                            log(st.session_state.user_name, "Create teacher", empid.strip())
                            st.session_state["ct_gen"] = ct_gen + 1
                            st.session_state["ct_flash"] = f"Teacher '{nm.strip()}' ({empid.strip()}) aur password safely save ho gaya hai."
                            st.toast(f"Teacher {nm.strip()} created!", icon="👩‍🏫")
                            st.rerun()

        st.markdown("#### All Teacher Accounts")
        for t in q("SELECT * FROM teachers ORDER BY name"):
            badge = "Active" if t["active"] and t["status"] == "approved" else t["status"].title()
            with st.expander(f"👩‍🏫 {t['name']} · {t['emp_id']} · {t['subject']} · [{badge}]"):
                st.write(f"**Email:** {t['email']} | **Subject:** {t['subject']} | **Status:** {t['status']} | **Active:** {'Yes' if t['active'] else 'No'}")
                x, y, z = st.columns(3)
                if x.button("✓ Activate", key=f"tact{t['id']}", use_container_width=True):
                    run("UPDATE teachers SET active=1,status='approved' WHERE id=?", (t["id"],))
                    log(st.session_state.user_name, "Activate teacher", t["emp_id"])
                    st.toast("Teacher activated.", icon="✅")
                    st.rerun()
                if y.button("⏸ Deactivate", key=f"tdeact{t['id']}", use_container_width=True):
                    run("UPDATE teachers SET active=0 WHERE id=?", (t["id"],))
                    log(st.session_state.user_name, "Deactivate teacher", t["emp_id"])
                    st.toast("Teacher deactivated.", icon="⏸️")
                    st.rerun()
                if z.button("🗑️ Delete", key=f"tdel{t['id']}", use_container_width=True):
                    run("DELETE FROM teachers WHERE id=?", (t["id"],))
                    log(st.session_state.user_name, "Delete teacher", t["emp_id"])
                    st.toast("Teacher deleted.", icon="🗑️")
                    st.rerun()

    elif page == "Branches & Subjects":
        header("Academic Setup", f"Manage branches, batches and subjects configured for {COLLEGE_NAME}", f"{COLLEGE_NAME} · Curriculum")
        x, y = st.columns(2)
        with x:
            with st.container(border=True):
                classes = q("SELECT * FROM classes ORDER BY name")
                card_header("Branches / Batches", "Create and manage course sections", f"{len(classes)} Batches")
                cls_gen = st.session_state.get("cls_gen", 0)
                with st.form(f"new_class_{cls_gen}"):
                    c1, c2 = st.columns([3, 1.3])
                    name = c1.text_input("New Branch / Batch Name", key=f"cls_nm_{cls_gen}", placeholder="e.g. B.Tech CSE - Sem 4", label_visibility="collapsed")
                    submit = c2.form_submit_button("+ Add Batch", use_container_width=True)
                    if submit:
                        if not name.strip():
                            st.error("Enter a class name.")
                        else:
                            try:
                                run("INSERT INTO classes(name) VALUES(?)", (name.strip(),))
                                st.session_state["cls_gen"] = cls_gen + 1
                                st.toast(f"Class '{name.strip()}' added!", icon="🏫")
                                st.rerun()
                            except sqlite3.IntegrityError:
                                st.error("Class already exists.")
                for r in classes:
                    a, b = st.columns([4, 1.2])
                    a.markdown(f"**{r['name']}**")
                    if b.button("Delete", key=f"cldel{r['id']}", use_container_width=True):
                        run("UPDATE students SET class_id=NULL WHERE class_id=?", (r["id"],))
                        run("DELETE FROM classes WHERE id=?", (r["id"],))
                        st.toast("Class removed.", icon="🗑️")
                        st.rerun()
        with y:
            with st.container(border=True):
                subjects = q("SELECT * FROM subjects ORDER BY name")
                card_header("Subjects", "Create and manage academic subjects", f"{len(subjects)} Subjects")
                sub_gen = st.session_state.get("sub_gen", 0)
                with st.form(f"new_subject_{sub_gen}"):
                    c1, c2 = st.columns([3, 1.3])
                    name = c1.text_input("New Subject Name", key=f"sub_nm_{sub_gen}", placeholder="e.g. Mathematics", label_visibility="collapsed")
                    submit = c2.form_submit_button("+ Add Subject", use_container_width=True)
                    if submit:
                        if not name.strip():
                            st.error("Enter a subject name.")
                        else:
                            try:
                                run("INSERT INTO subjects(name) VALUES(?)", (name.strip(),))
                                st.session_state["sub_gen"] = sub_gen + 1
                                st.toast(f"Subject '{name.strip()}' added!", icon="📚")
                                st.rerun()
                            except sqlite3.IntegrityError:
                                st.error("Subject already exists.")
                for r in subjects:
                    a, b = st.columns([4, 1.2])
                    a.markdown(f"**{r['name']}**")
                    if b.button("Delete", key=f"subdel{r['id']}", use_container_width=True):
                        run("DELETE FROM marks WHERE subject_id=?", (r["id"],))
                        run("DELETE FROM subjects WHERE id=?", (r["id"],))
                        st.toast("Subject removed.", icon="🗑️")
                        st.rerun()

    elif page == "Academic Records":
        header("Marks & Grades", "Review student academic performance across subjects", "Examination Records")
        rows = q(
            "SELECT s.name, s.roll_no, COALESCE(cl.name,'—') class_name, sub.name subject, m.marks, m.max_marks "
            "FROM marks m JOIN students s ON s.id=m.student_id JOIN subjects sub ON sub.id=m.subject_id "
            "LEFT JOIN classes cl ON cl.id=s.class_id ORDER BY s.name, sub.name"
        )
        if rows:
            df = pd.DataFrame([dict(r) for r in rows])
            df["percentage"] = (df.marks / df.max_marks * 100).round(2)
            df["grade"] = df.percentage.map(grade)

            with st.container(border=True):
                card_header("Filter Academic Records", "Narrow results by subject or student", "Filter Card")
                f1, f2 = st.columns(2)
                sub_opts = ["All Subjects"] + sorted(df["subject"].unique().tolist())
                sel_sub = f1.selectbox("Subject", sub_opts)
                stu_q = f2.text_input("Search Student / Roll No", placeholder="Filter by name or roll no...")
                filtered = df.copy()
                if sel_sub != "All Subjects":
                    filtered = filtered[filtered["subject"] == sel_sub]
                if stu_q.strip():
                    mask = filtered["name"].str.contains(stu_q.strip(), case=False, na=False) | filtered["roll_no"].str.contains(stu_q.strip(), case=False, na=False)
                    filtered = filtered[mask]

            m1, m2, m3 = st.columns(3)
            m1.metric("Records Shown", len(filtered))
            m2.metric("Average Score", f"{filtered['percentage'].mean():.1f}%" if not filtered.empty else "—")
            pass_cnt = int((filtered["percentage"] >= 33).sum()) if not filtered.empty else 0
            m3.metric("Pass Rate", f"{(pass_cnt / len(filtered) * 100):.1f}%" if not filtered.empty else "—")

            with st.container(border=True):
                card_header("Marks Sheet", "Subject-wise marks and computed grades", "Results Table")
                st.dataframe(filtered, use_container_width=True, hide_index=True)
        else:
            st.info("No marks have been entered yet.")

    elif page == "Attendance":
        header("Attendance Overview", "Review and filter daily attendance records", "Attendance Ledger")
        rows = q(
            "SELECT s.name, s.roll_no, a.attendance_date, a.status, a.marked_by FROM attendance a JOIN students s ON s.id=a.student_id ORDER BY a.attendance_date DESC, s.name"
        )
        if rows:
            df = pd.DataFrame([dict(r) for r in rows])
            with st.container(border=True):
                card_header("Filter Attendance", "Filter by status or student name", "Filter Card")
                f1, f2 = st.columns(2)
                st_opt = f1.selectbox("Status", ["All", "Present", "Absent", "Leave"])
                q_txt = f2.text_input("Search Student / Roll No", placeholder="Filter by name or roll no...")
                filtered = df.copy()
                if st_opt != "All":
                    filtered = filtered[filtered["status"] == st_opt]
                if q_txt.strip():
                    mask = filtered["name"].str.contains(q_txt.strip(), case=False, na=False) | filtered["roll_no"].str.contains(q_txt.strip(), case=False, na=False)
                    filtered = filtered[mask]

            k1, k2, k3 = st.columns(3)
            k1.metric("Present", int((filtered["status"] == "Present").sum()))
            k2.metric("Absent", int((filtered["status"] == "Absent").sum()))
            k3.metric("Leave", int((filtered["status"] == "Leave").sum()))

            with st.container(border=True):
                card_header("Attendance Log", "Daily student attendance records", f"{len(filtered)} Entries")
                st.dataframe(filtered, use_container_width=True, hide_index=True)
        else:
            st.info("No attendance recorded yet.")

    elif page == "Reports & Export":
        header("Reports & Export", f"Download official {COLLEGE_NAME} records in CSV or Excel format", f"{COLLEGE_NAME} · Exports")
        students = q(
            "SELECT s.name,s.roll_no,s.age,s.email,COALESCE(cl.name,'') class_name,s.active FROM students s LEFT JOIN classes cl ON cl.id=s.class_id"
        )
        teachers = q("SELECT name,emp_id,email,subject,status,active FROM teachers")
        attendance = q(
            "SELECT s.name,s.roll_no,a.attendance_date,a.status FROM attendance a JOIN students s ON s.id=a.student_id"
        )
        cols = st.columns(3)
        datasets = [
            ("Student Records", "All enrolled student profiles", students),
            ("Teacher Records", "Staff accounts and approvals", teachers),
            ("Attendance Records", "Complete daily attendance log", attendance),
        ]
        for idx, (label, sub, rows) in enumerate(datasets):
            with cols[idx]:
                with st.container(border=True):
                    card_header(label, sub, f"{len(rows)} Rows")
                    df = pd.DataFrame([dict(r) for r in rows])
                    if not df.empty:
                        st.download_button(
                            "⬇ Download CSV",
                            df.to_csv(index=False).encode("utf-8-sig"),
                            file_name=label.lower().replace(" ", "_") + ".csv",
                            mime="text/csv",
                            use_container_width=True,
                        )
                        try:
                            buf = io.BytesIO()
                            df.to_excel(buf, index=False)
                            st.download_button(
                                "⬇ Download Excel (.xlsx)",
                                buf.getvalue(),
                                file_name=label.lower().replace(" ", "_") + ".xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                use_container_width=True,
                            )
                        except Exception:
                            st.caption("Excel export requires openpyxl; CSV export is available.")
                    else:
                        st.caption("No records available.")

    elif page == "Activity Log":
        header("Activity Log", "Recent administrative and academic audit trail", "System Audit")
        rows = q("SELECT actor Actor, action Action, details Details, created_at Timestamp FROM activity ORDER BY id DESC LIMIT 200")
        with st.container(border=True):
            card_header("Audit Trail", "Last 200 recorded system actions", f"{len(rows)} Events")
            if rows:
                st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True, hide_index=True)
            else:
                st.info("No activity yet.")


# ============================== TEACHER ===================================
elif role == "teacher":
    teacher = one("SELECT * FROM teachers WHERE id=?", (st.session_state.user_id,))
    if not teacher or teacher["status"] != "approved" or not teacher["active"]:
        st.error("This teacher account is inactive. Contact Admin.")
        logout()

    if page == "Faculty Overview":
        header(
            f"Welcome, {teacher['name']}",
            f"Manage student performance, grades and daily attendance — {COLLEGE_NAME}",
            f"{COLLEGE_NAME} · Faculty Workspace",
            f"ID: {teacher['emp_id']}",
        )
        a, b, c = st.columns(3)
        a.metric("Active Students", one("SELECT COUNT(*) n FROM students WHERE active=1")["n"])
        b.metric("Subjects", one("SELECT COUNT(*) n FROM subjects")["n"])
        c.metric("My Subject", teacher["subject"] or "—")

        q1, q2, q3 = st.columns(3)
        if q1.button("📝 Enter Marks", use_container_width=True, type="primary"):
            navigate_to("Enter Marks")
        if q2.button("📅 Mark Attendance", use_container_width=True):
            navigate_to("Manage Attendance")
        if q3.button("👥 Student Directory", use_container_width=True):
            navigate_to("Student Directory")

        left, right = st.columns(2)
        with left:
            with st.container(border=True):
                card_header("Recent Marks Updated", "Latest entries across subjects", "Marks Feed")
                recent_m = q(
                    "SELECT s.name Student, sub.name Subject, m.marks Marks, m.max_marks Max FROM marks m JOIN students s ON s.id=m.student_id JOIN subjects sub ON sub.id=m.subject_id ORDER BY m.updated_at DESC LIMIT 6"
                )
                if recent_m:
                    st.dataframe(pd.DataFrame([dict(r) for r in recent_m]), use_container_width=True, hide_index=True)
                else:
                    st.info("No marks entered yet.")
        with right:
            with st.container(border=True):
                card_header("Recent Attendance", "Latest attendance submissions", "Attendance Feed")
                recent_a = q(
                    "SELECT s.name Student, a.attendance_date Date, a.status Status FROM attendance a JOIN students s ON s.id=a.student_id ORDER BY a.attendance_date DESC, a.id DESC LIMIT 6"
                )
                if recent_a:
                    st.dataframe(pd.DataFrame([dict(r) for r in recent_a]), use_container_width=True, hide_index=True)
                else:
                    st.info("No attendance recorded yet.")

    elif page == "Student Directory":
        header("Student Directory", "Search and view student academic summaries", "Faculty Directory")
        _, box, _ = st.columns([0.5, 2, 0.5])
        with box:
            with st.container(border=True):
                card_header("Search Student", "Filter active students by name or roll number", "Directory Filter")
                search = st.text_input("Search Name or Roll Number", placeholder="e.g. Aarav or 101...")

        rows = q(
            "SELECT s.id, s.name, s.roll_no, COALESCE(cl.name,'—') class_name FROM students s LEFT JOIN classes cl ON cl.id=s.class_id WHERE s.active=1 AND (s.name LIKE ? OR s.roll_no LIKE ?) ORDER BY s.name",
            (f"%{search}%", f"%{search}%"),
        )
        if not rows:
            st.info("No matching active students found.")
        for r in rows:
            with st.expander(f"🎓 {r['name']} · Roll: {r['roll_no']} · Class: {r['class_name']}"):
                marks, total, mx, pct = student_summary(r["id"])
                k1, k2, k3 = st.columns(3)
                k1.metric("Total Marks", f"{total:g} / {mx:g}" if mx else "—")
                k2.metric("Overall Percentage", f"{pct:.1f}%" if mx else "—")
                k3.metric("Overall Grade", grade(pct) if mx else "N/A")
                if marks:
                    st.dataframe(
                        pd.DataFrame(
                            [
                                {
                                    "Subject": m["subject"],
                                    "Marks": m["marks"],
                                    "Maximum": m["max_marks"],
                                    "Grade": grade(m["marks"] / m["max_marks"] * 100),
                                }
                                for m in marks
                            ]
                        ),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.caption("No marks entered.")

    elif page == "Enter Marks":
        header("Marks & Grade Entry", "Add or update subject-wise marks; grades are calculated automatically", "Academic Grading")
        students = q("SELECT id,name,roll_no FROM students WHERE active=1 ORDER BY name")
        subjects = q("SELECT id,name FROM subjects ORDER BY name")
        if not students or not subjects:
            st.warning("Admin must add students and subjects first.")
        else:
            left, right = st.columns([1.2, 1])
            with left:
                with st.container(border=True):
                    card_header("Marks Entry Card", "Select student and subject to record score", "Grade Card")
                    stu = st.selectbox("Student", students, format_func=lambda r: f"{r['name']} ({r['roll_no']})")
                    sub = st.selectbox("Subject", subjects, format_func=lambda r: r["name"])
                    old = one("SELECT marks,max_marks FROM marks WHERE student_id=? AND subject_id=?", (stu["id"], sub["id"]))
                    with st.form("teacher_marks"):
                        c1, c2 = st.columns(2)
                        maximum = c1.number_input(
                            "Maximum Marks",
                            min_value=1.0,
                            max_value=1000.0,
                            value=float(old["max_marks"]) if old else 100.0,
                        )
                        marks = c2.number_input(
                            "Marks Obtained",
                            min_value=0.0,
                            max_value=float(maximum),
                            value=min(float(old["marks"]), float(maximum)) if old else 0.0,
                        )
                        pct_live = (marks / maximum * 100) if maximum else 0
                        st.markdown(
                            f"""
                            <div class="grade-preview-bar">
                              <span>Current / Calculated Grade</span>
                              <b>{pct_live:.1f}% · Grade {grade(pct_live)}</b>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        submit = st.form_submit_button("💾 Save Marks", use_container_width=True)
                        if submit:
                            with connect() as c:
                                c.execute(
                                    "INSERT INTO marks(student_id,subject_id,marks,max_marks,updated_by,updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP) "
                                    "ON CONFLICT(student_id,subject_id) DO UPDATE SET marks=excluded.marks,max_marks=excluded.max_marks,updated_by=excluded.updated_by,updated_at=CURRENT_TIMESTAMP",
                                    (stu["id"], sub["id"], marks, maximum, teacher["emp_id"]),
                                )
                            log(teacher["emp_id"], "Save marks", f"{stu['roll_no']} / {sub['name']}: {marks}/{maximum}")
                            st.toast(f"Saved {marks}/{maximum} ({grade(marks/maximum*100)})", icon="✅")
                            st.success(f"Saved. Grade: {grade(marks/maximum*100)}")
                            st.rerun()

            with right:
                with st.container(border=True):
                    card_header(f"{stu['name']} — Report Card", f"Roll No: {stu['roll_no']}", "Live Summary")
                    s_rows, s_tot, s_mx, s_pct = student_summary(stu["id"])
                    if s_rows:
                        st.metric("Overall Grade", f"{grade(s_pct)} ({s_pct:.1f}%)")
                        st.dataframe(
                            pd.DataFrame(
                                [
                                    {
                                        "Subject": m["subject"],
                                        "Score": f"{m['marks']:g}/{m['max_marks']:g}",
                                        "Grade": grade(m["marks"] / m["max_marks"] * 100),
                                    }
                                    for m in s_rows
                                ]
                            ),
                            use_container_width=True,
                            hide_index=True,
                        )
                    else:
                        st.info("No marks recorded for this student yet.")

    elif page == "Manage Attendance":
        header("Attendance Management", "Mark single or bulk daily student attendance", "Daily Roll Call")
        students = q("SELECT id,name,roll_no FROM students WHERE active=1 ORDER BY name")
        if not students:
            st.info("No active students.")
        else:
            left, right = st.columns([1.05, 1.25])
            with left:
                with st.container(border=True):
                    card_header("Mark Attendance Card", "Record daily status for a student", "Attendance Form")
                    t_single, t_bulk = st.tabs(["Single Student", "Quick Bulk Mark"])
                    with t_single:
                        day = st.date_input("Attendance Date", value=date.today(), key="att_single_date")
                        status_opts = ["Present", "Absent", "Leave"]
                        with st.form("attendance_form"):
                            selected = st.selectbox("Student", students, format_func=lambda r: f"{r['name']} ({r['roll_no']})")
                            status = st.selectbox("Status", status_opts)
                            submit = st.form_submit_button("✓ Save Attendance", use_container_width=True)
                            if submit:
                                with connect() as c:
                                    c.execute(
                                        "INSERT INTO attendance(student_id,attendance_date,status,marked_by) VALUES(?,?,?,?) "
                                        "ON CONFLICT(student_id,attendance_date) DO UPDATE SET status=excluded.status,marked_by=excluded.marked_by",
                                        (selected["id"], day.isoformat(), status, teacher["emp_id"]),
                                    )
                                log(teacher["emp_id"], "Mark attendance", f"{selected['roll_no']} {day} {status}")
                                st.toast(f"{selected['name']}: {status}", icon="📅")
                                st.success("Attendance saved.")
                                st.rerun()
                    with t_bulk:
                        b_day = st.date_input("Date", value=date.today(), key="att_bulk_date")
                        b_status = st.selectbox("Mark All Selected As", ["Present", "Absent", "Leave"], key="att_bulk_status")
                        sel_ids = st.multiselect(
                            "Select Students",
                            students,
                            default=students,
                            format_func=lambda r: f"{r['name']} ({r['roll_no']})",
                        )
                        if st.button("✓ Apply to Selected Students", use_container_width=True, type="primary"):
                            if not sel_ids:
                                st.warning("Select at least one student.")
                            else:
                                with connect() as c:
                                    for st_row in sel_ids:
                                        c.execute(
                                            "INSERT INTO attendance(student_id,attendance_date,status,marked_by) VALUES(?,?,?,?) "
                                            "ON CONFLICT(student_id,attendance_date) DO UPDATE SET status=excluded.status,marked_by=excluded.marked_by",
                                            (st_row["id"], b_day.isoformat(), b_status, teacher["emp_id"]),
                                        )
                                log(teacher["emp_id"], "Bulk attendance", f"{len(sel_ids)} students on {b_day}: {b_status}")
                                st.toast(f"Marked {len(sel_ids)} students as {b_status}!", icon="✅")
                                st.rerun()

            with right:
                with st.container(border=True):
                    card_header("Recent Attendance Log", "Latest 100 attendance records", "History")
                    rows = q(
                        "SELECT s.name Name, s.roll_no 'Roll No', a.attendance_date Date, a.status Status FROM attendance a JOIN students s ON s.id=a.student_id ORDER BY a.attendance_date DESC, a.id DESC LIMIT 100"
                    )
                    if rows:
                        st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True, hide_index=True)
                    else:
                        st.caption("No attendance records yet.")

    elif page == "My Profile":
        header("Teacher Profile", "Your registered staff information", "Official Faculty ID")
        render_profile_card(
            teacher["name"],
            f"Employee ID: {teacher['emp_id']}",
            [
                ("Full Name", teacher["name"]),
                ("Employee ID", teacher["emp_id"]),
                ("Primary Subject", teacher["subject"]),
                ("Email", teacher["email"]),
                ("Age", teacher["age"]),
                ("Account Status", str(teacher["status"]).title()),
            ],
        )


# ============================== STUDENT ===================================
else:
    student = one(
        "SELECT s.*, COALESCE(cl.name,'—') class_name FROM students s LEFT JOIN classes cl ON cl.id=s.class_id WHERE s.id=?",
        (st.session_state.user_id,),
    )
    if not student or not student["active"]:
        st.error("Student account is inactive. Contact Admin.")
        logout()

    marks, total, mx, pct = student_summary(student["id"])
    att_rows = q("SELECT attendance_date,status FROM attendance WHERE student_id=? ORDER BY attendance_date DESC", (student["id"],))
    att_total = len(att_rows)
    att_present = sum(r["status"] == "Present" for r in att_rows)
    att_pct = (att_present / att_total * 100) if att_total else None

    if page == "My Dashboard":
        header(
            f"Welcome, {student['name']}",
            f"Your personal academic performance and attendance overview — {COLLEGE_NAME}",
            f"{COLLEGE_NAME} · Student Portal",
            f"Roll No: {student['roll_no']} · {student['class_name']}",
        )
        a, b, c, d = st.columns(4)
        a.metric("Roll Number", student["roll_no"])
        b.metric("Branch / Batch", student["class_name"])
        c.metric("Overall Score", f"{pct:.1f}%" if mx else "—")
        d.metric("Overall Grade", grade(pct) if mx else "N/A")

        left, right = st.columns([1.3, 1])
        with left:
            with st.container(border=True):
                card_header("Subject Performance", "Marks percentage across your subjects", "Chart")
                if marks:
                    chart_df = pd.DataFrame(
                        [{"Subject": m["subject"], "Percentage": round(m["marks"] / m["max_marks"] * 100, 1)} for m in marks]
                    ).set_index("Subject")
                    st.bar_chart(chart_df, height=230)
                else:
                    st.info("Your marks have not been published yet.")

        with right:
            with st.container(border=True):
                card_header("Attendance Summary", "Overall presence record", "Read-Only")
                if att_pct is not None:
                    st.metric("Attendance Rate", f"{att_pct:.1f}%", f"{att_present} / {att_total} Days Present")
                    st.progress(min(max(att_pct / 100.0, 0.0), 1.0))
                else:
                    st.info("No attendance records available yet.")
                st.caption("Your account is view-only. Only authorized teachers and Admin can update academic records.")

    elif page == "My Results":
        header("My Results", "Subject-wise marks and automatically calculated grades", "Report Card")
        if marks:
            df = pd.DataFrame(
                [
                    {
                        "Subject": m["subject"],
                        "Marks Obtained": m["marks"],
                        "Maximum Marks": m["max_marks"],
                        "Percentage": round(m["marks"] / m["max_marks"] * 100, 2),
                        "Grade": grade(m["marks"] / m["max_marks"] * 100),
                    }
                    for m in marks
                ]
            )
            a, b, c = st.columns(3)
            a.metric("Total Marks", f"{total:g} / {mx:g}")
            b.metric("Percentage", f"{pct:.2f}%")
            c.metric("Overall Grade", grade(pct))

            with st.container(border=True):
                card_header("Subject-Wise Statement of Marks", f"Student: {student['name']} ({student['roll_no']})", "Official Copy")
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.download_button(
                    "⬇ Download My Result CSV",
                    df.to_csv(index=False).encode("utf-8-sig"),
                    file_name=f"result_{student['roll_no']}.csv",
                    mime="text/csv",
                )
        else:
            st.info("Your marks have not been published yet.")

    elif page == "My Attendance":
        header("My Attendance", "Your personal daily attendance record", "Attendance Record")
        if att_rows:
            absent_cnt = sum(r["status"] == "Absent" for r in att_rows)
            leave_cnt = sum(r["status"] == "Leave" for r in att_rows)
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Attendance %", f"{att_pct:.1f}%")
            k2.metric("Present Days", att_present)
            k3.metric("Absent Days", absent_cnt)
            k4.metric("Leave Days", leave_cnt)

            with st.container(border=True):
                card_header("Daily Attendance Ledger", "Most recent dates first", f"{att_total} Days")
                st.dataframe(pd.DataFrame([dict(r) for r in att_rows]), use_container_width=True, hide_index=True)
        else:
            st.info("No attendance records available.")

    elif page == "My Profile":
        header("My Profile", "Your registered student information", "Official Student Card")
        render_profile_card(
            student["name"],
            f"Roll No: {student['roll_no']}",
            [
                ("Full Name", student["name"]),
                ("Roll Number", student["roll_no"]),
                ("Branch / Batch", student["class_name"]),
                ("Age", student["age"]),
                ("Email", student["email"]),
                ("Portal Access", "Active (View-Only)" if student["active"] else "Inactive"),
            ],
        )
