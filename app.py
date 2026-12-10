
import streamlit as st
import sqlite3
import requests
from datetime import datetime, date, time
from pathlib import Path
from pypdf import PdfReader

# ============================================================
# TITANS AI — PREMIUM SA01 EDITION
# ============================================================

st.set_page_config(
    page_title="TITANS AI | Intelligent Workspace",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

DB_PATH = Path(__file__).with_name("nexora.db")
OLLAMA_URL = "http://localhost:11434/api/generate"

# ============================================================
# DATABASE AND COMPATIBILITY MIGRATION
# ============================================================

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL,
                priority TEXT DEFAULT 'Medium',
                due_date TEXT,
                completed INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)

        # Upgrade older SA01 task databases without deleting existing tasks.
        existing_columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(tasks)").fetchall()
        }

        migrations = {
            "priority": "ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'Medium'",
            "due_date": "ALTER TABLE tasks ADD COLUMN due_date TEXT",
            "created_at": "ALTER TABLE tasks ADD COLUMN created_at TEXT"
        }

        for column, statement in migrations.items():
            if column not in existing_columns:
                conn.execute(statement)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                meeting_date TEXT,
                meeting_time TEXT,
                description TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                reminder_date TEXT,
                reminder_time TEXT,
                completed INTEGER DEFAULT 0
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS email_drafts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipient TEXT,
                subject TEXT,
                body TEXT,
                created_at TEXT
            )
        """)


initialize_database()


def run_query(query, values=(), fetch=False):
    with get_connection() as conn:
        cursor = conn.execute(query, values)
        if fetch:
            return cursor.fetchall()
        conn.commit()
        return cursor.lastrowid


# ============================================================
# PREMIUM CSS — AURORA, GRID, PARTICLES AND GLASSMORPHISM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --purple: #a855f7;
    --cyan: #22d3ee;
    --dark: #080914;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #080914;
    color: #f8fafc;
    overflow-x: hidden;
}

/* MOVING AURORA WALLPAPER */
.stApp::before {
    content: "";
    position: fixed;
    inset: -50%;
    z-index: 0;
    pointer-events: none;
    background:
        radial-gradient(ellipse at 20% 25%, rgba(147,51,234,.32), transparent 35%),
        radial-gradient(ellipse at 80% 35%, rgba(6,182,212,.25), transparent 35%),
        radial-gradient(ellipse at 50% 85%, rgba(124,58,237,.22), transparent 40%);
    filter: blur(55px);
    animation: auroraMove 18s ease-in-out infinite alternate;
}

@keyframes auroraMove {
    0% {
        transform: translate(-5%,-3%) rotate(0deg) scale(1);
    }
    50% {
        transform: translate(4%,5%) rotate(8deg) scale(1.12);
    }
    100% {
        transform: translate(-2%,6%) rotate(-8deg) scale(1.05);
    }
}

/* MOVING CYBER GRID */
.stApp::after {
    content: "";
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(168,85,247,.045) 1px, transparent 1px),
        linear-gradient(90deg, rgba(34,211,238,.04) 1px, transparent 1px);
    background-size: 55px 55px;
    mask-image: linear-gradient(to bottom, black, transparent 85%);
    animation: gridMove 25s linear infinite;
}

@keyframes gridMove {
    from { background-position: 0 0; }
    to { background-position: 55px 55px; }
}

/* FLOATING PARTICLES */
[data-testid="stAppViewContainer"] {
    position: relative;
    isolation: isolate;
}

[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    background-image:
        radial-gradient(2px 2px at 15% 25%, #c084fc 70%, transparent),
        radial-gradient(2px 2px at 45% 65%, #22d3ee 70%, transparent),
        radial-gradient(3px 3px at 75% 20%, #a855f7 70%, transparent),
        radial-gradient(2px 2px at 85% 80%, #67e8f9 70%, transparent),
        radial-gradient(2px 2px at 30% 85%, #c084fc 70%, transparent);
    background-size: 320px 320px;
    opacity: .45;
    animation: particleFloat 30s linear infinite;
}

@keyframes particleFloat {
    from { transform: translateY(0); }
    to { transform: translateY(-320px); }
}

/* CONTENT ABOVE BACKGROUND */
[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    position: relative;
    z-index: 2;
}

/* BRAND */
.brand {
    font-size: 2rem;
    font-weight: 900;
    letter-spacing: 3px;
    background: linear-gradient(90deg, #c084fc, #22d3ee);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.brand-sub {
    color: #94a3b8;
    font-size: .7rem;
    letter-spacing: 4px;
}

.online-pill {
    display: inline-block;
    padding: 9px 15px;
    border: 1px solid rgba(34,211,238,.35);
    border-radius: 30px;
    color: #67e8f9;
    background: rgba(8,145,178,.10);
    font-size: .75rem;
    letter-spacing: 1px;
    box-shadow: 0 0 20px rgba(34,211,238,.10);
}

/* CENTRED FLOATING NAVIGATION — DESIGN A */
div[role="radiogroup"] {
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 8px !important;
    background: rgba(17,19,38,.78);
    border: 1px solid rgba(168,85,247,.28);
    border-radius: 22px;
    padding: 12px 14px;
    backdrop-filter: blur(18px);
    box-shadow: 0 10px 35px rgba(0,0,0,.25);
}

div[role="radiogroup"] label {
    background: rgba(255,255,255,.035);
    border: 1px solid rgba(255,255,255,.07);
    border-radius: 14px;
    padding: 9px 15px;
    transition: all .25s ease;
}

div[role="radiogroup"] label:hover {
    border-color: #22d3ee;
    background: rgba(34,211,238,.10);
    transform: translateY(-2px);
}

div[role="radiogroup"] label p {
    color: #dbeafe !important;
    font-size: .82rem;
    font-weight: 600;
}

div[role="radiogroup"] label > div:first-child {
    display: none !important;
}

/* GLASS CARDS */
.glass-card {
    background: linear-gradient(135deg, rgba(28,31,57,.88), rgba(14,17,34,.82));
    border: 1px solid rgba(168,85,247,.23);
    border-radius: 22px;
    padding: 23px;
    box-shadow: 0 12px 35px rgba(0,0,0,.20);
    backdrop-filter: blur(18px);
    transition: all .3s ease;
    height: 100%;
}

.glass-card:hover {
    transform: translateY(-5px);
    border-color: rgba(34,211,238,.55);
    box-shadow: 0 12px 35px rgba(34,211,238,.12);
}

.metric-number {
    font-size: 2.1rem;
    font-weight: 800;
    background: linear-gradient(90deg, #c084fc, #22d3ee);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.metric-label {
    color: #94a3b8;
    font-size: .85rem;
}

/* HERO */
.hero {
    border: 1px solid rgba(168,85,247,.30);
    border-radius: 28px;
    padding: 42px;
    background:
        radial-gradient(circle at 90% 10%, rgba(34,211,238,.17), transparent 35%),
        linear-gradient(120deg, rgba(50,25,91,.65), rgba(13,22,44,.82));
    box-shadow: 0 15px 50px rgba(0,0,0,.25);
    animation: appear .7s ease both;
}

@keyframes appear {
    from { opacity: 0; transform: translateY(16px); }
    to { opacity: 1; transform: translateY(0); }
}

.hero-title {
    font-size: clamp(2.3rem, 5vw, 4.4rem);
    line-height: 1.08;
    font-weight: 900;
    background: linear-gradient(90deg, #fff, #c084fc, #67e8f9, #fff);
    background-size: 250% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: titleGlow 6s linear infinite;
}

@keyframes titleGlow {
    to { background-position: 250% center; }
}

.section-kicker {
    color: #67e8f9;
    letter-spacing: 3px;
    font-size: .72rem;
    font-weight: 700;
}

.section-title {
    font-size: 1.8rem;
    font-weight: 800;
    color: #f8fafc;
}

/* DEVELOPER CARDS */
.profile-card {
    text-align: center;
    padding: 25px 15px;
    border-radius: 22px;
    background: linear-gradient(145deg, rgba(39,29,68,.85), rgba(13,25,43,.9));
    border: 1px solid rgba(34,211,238,.25);
    transition: all .3s ease;
    height: 100%;
}

.profile-card:hover {
    transform: translateY(-7px);
    border-color: #a855f7;
    box-shadow: 0 0 28px rgba(168,85,247,.18);
}

.profile-avatar {
    width: 76px;
    height: 76px;
    border-radius: 50%;
    margin: 0 auto 14px auto;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.6rem;
    font-weight: 800;
    color: white;
    background: linear-gradient(135deg, #9333ea, #0891b2);
    box-shadow: 0 0 25px rgba(34,211,238,.20);
}

/* BUTTONS */
div.stButton > button {
    border: 1px solid rgba(34,211,238,.35);
    border-radius: 12px;
    color: white;
    background: linear-gradient(100deg, #6d28d9, #0e7490);
    font-weight: 700;
    transition: all .25s ease;
}

div.stButton > button:hover {
    border-color: #67e8f9;
    box-shadow: 0 0 22px rgba(34,211,238,.25);
    transform: translateY(-2px);
}

/* INPUTS */
.stTextInput input,
.stTextArea textarea,
.stDateInput input,
.stTimeInput input {
    background: rgba(15,20,39,.85) !important;
    color: white !important;
    border-color: rgba(168,85,247,.30) !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploader"] {
    background: rgba(20,23,44,.65);
    border: 1px dashed rgba(34,211,238,.35);
    border-radius: 18px;
    padding: 12px;
}

hr {
    border-color: rgba(148,163,184,.16);
}

footer, #MainMenu {
    visibility: hidden;
}

@media (max-width: 700px) {
    .hero { padding: 25px; }
    .brand { font-size: 1.55rem; }
    div[role="radiogroup"] { border-radius: 16px; }
}

/* SAFETY OVERRIDE: keep decorative layers behind Streamlit content.
   This avoids a blank/black page if the browser stacks pseudo-elements
   above the app content. */
.stApp {
    position: relative !important;
    isolation: isolate !important;
    background:
        radial-gradient(ellipse at 15% 15%, rgba(147,51,234,.22), transparent 42%),
        radial-gradient(ellipse at 85% 25%, rgba(6,182,212,.16), transparent 40%),
        #080914 !important;
    color: #f8fafc !important;
}
.stApp::before,
.stApp::after,
[data-testid="stAppViewContainer"]::before {
    display: none !important;
}
[data-testid="stMain"],
[data-testid="stAppViewContainer"],
.block-container {
    position: relative !important;
    z-index: 1 !important;
}

/* FINAL POLISH: soft depth, intentional motion and accessible focus states. */
.block-container > div {
    animation: contentRise .55s cubic-bezier(.2,.7,.2,1) both;
}

@keyframes contentRise {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

.glass-card, .profile-card, .hero {
    overflow: hidden;
    position: relative;
}

.glass-card::after, .profile-card::after, .hero::after {
    content: "";
    position: absolute;
    top: 0;
    left: -120%;
    width: 55%;
    height: 100%;
    pointer-events: none;
    background: linear-gradient(105deg, transparent, rgba(255,255,255,.08), transparent);
    transform: skewX(-18deg);
    transition: left .7s ease;
}

.glass-card:hover::after, .profile-card:hover::after, .hero:hover::after {
    left: 130%;
}

div.stButton > button:focus-visible,
div[data-baseweb="select"] > div:focus-within,
input:focus-visible, textarea:focus-visible {
    outline: 2px solid #67e8f9 !important;
    outline-offset: 3px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: rgba(168,85,247,.20) !important;
    border-radius: 18px !important;
    background: rgba(17,19,38,.42);
    transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-2px);
    border-color: rgba(34,211,238,.45) !important;
    box-shadow: 0 10px 28px rgba(0,0,0,.18);
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: .01ms !important;
        scroll-behavior: auto !important;
    }
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# SHARED HELPERS
# ============================================================

def section_heading(kicker, title, description=""):
    st.markdown(
        f'<div class="section-kicker">{kicker}</div>'
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )
    if description:
        st.caption(description)


def glass_card(number, label, icon):
    st.markdown(f"""
        <div class="glass-card">
            <div style="font-size:1.5rem">{icon}</div>
            <div class="metric-number">{number}</div>
            <div class="metric-label">{label}</div>
        </div>
    """, unsafe_allow_html=True)


def ask_ollama(prompt, model="llama3.2"):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            },
            timeout=180
        )
        response.raise_for_status()
        return response.json().get(
            "response",
            "The AI returned an empty response."
        )
    except requests.exceptions.ConnectionError:
        return (
            "Cannot connect to Ollama. Please open Ollama and check "
            "that its local service is running."
        )
    except requests.exceptions.Timeout:
        return "The AI request timed out. Please try a shorter prompt."
    except Exception as error:
        return f"AI connection error: {error}"


# ============================================================
# HEADER AND NAVIGATION
# ============================================================

header_left, header_right = st.columns([4, 1])

with header_left:
    st.markdown("""
        <div class="brand">✦ TITANS AI</div>
        <div class="brand-sub">INTELLIGENCE • PRODUCTIVITY • INNOVATION</div>
    """, unsafe_allow_html=True)

with header_right:
    st.markdown(
        '<div style="text-align:right;padding-top:12px">'
        '<span class="online-pill">● SYSTEM READY</span></div>',
        unsafe_allow_html=True
    )

st.write("")

pages = [
    "Dashboard",
    "AI Assistant",
    "Tasks",
    "Email",
    "Meetings",
    "Reminders",
    "Documents",
    "About Us"
]

if "navigation" not in st.session_state:
    st.session_state.navigation = "Dashboard"

if st.session_state.navigation not in pages:
    st.session_state.navigation = "Dashboard"

selected_page = st.radio(
    "Main navigation",
    pages,
    horizontal=True,
    label_visibility="collapsed",
    index=pages.index(st.session_state.navigation)
)

st.session_state.navigation = selected_page
st.write("")


# ============================================================
# DASHBOARD
# ============================================================

if selected_page == "Dashboard":

    tasks = run_query("SELECT * FROM tasks", fetch=True)
    meetings = run_query("SELECT * FROM meetings", fetch=True)
    reminders = run_query("SELECT * FROM reminders", fetch=True)

    total_tasks = len(tasks)
    completed_tasks = sum(row["completed"] for row in tasks)
    pending_tasks = total_tasks - completed_tasks
    total_meetings = len(meetings)
    pending_reminders = sum(not row["completed"] for row in reminders)

    st.markdown("""
        <div class="hero">
            <div class="section-kicker">YOUR INTELLIGENT WORKSPACE</div>
            <div class="hero-title">Think Smarter.<br>Work Faster.</div>
            <p style="color:#cbd5e1;font-size:1.05rem;max-width:650px">
                Welcome to TITANS AI — your unified workspace for
                intelligent assistance, productivity, planning and
                document insights.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.write("")
    section_heading("LIVE OVERVIEW", "Your workspace at a glance")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        glass_card(total_tasks, "Total Tasks", "✦")
    with c2:
        glass_card(completed_tasks, "Completed Tasks", "✓")
    with c3:
        glass_card(pending_tasks, "Pending Tasks", "◷")
    with c4:
        glass_card(total_meetings, "Meetings Planned", "⌁")

    st.write("")
    left, right = st.columns([1.4, 1])

    with left:
        section_heading("PRODUCTIVITY", "Task analytics")

        if total_tasks:
            chart_data = {
                "Task status": ["Completed", "Pending"],
                "Number of tasks": [completed_tasks, pending_tasks]
            }
            st.bar_chart(
                chart_data,
                x="Task status",
                y="Number of tasks",
                color="#a855f7"
            )
        else:
            st.info("Add your first task to start tracking productivity.")

    with right:
        section_heading("QUICK ACCESS", "Launch a workspace")

        if st.button("✦ Open AI Assistant", use_container_width=True):
            st.session_state.navigation = "AI Assistant"
            st.rerun()

        if st.button("✓ Manage Tasks", use_container_width=True):
            st.session_state.navigation = "Tasks"
            st.rerun()

        if st.button("▤ Open Documents", use_container_width=True):
            st.session_state.navigation = "Documents"
            st.rerun()

    st.write("")
    section_heading("UP NEXT", "Your upcoming tasks")

    upcoming = [row for row in tasks if not row["completed"]][:5]

    if upcoming:
        for task in upcoming:
            due = task["due_date"] or "No due date"
            st.markdown(
                f'<div class="glass-card" style="padding:14px;margin-bottom:9px">'
                f'<b>{task["task"]}</b>'
                f'<span style="float:right;color:#67e8f9">{task["priority"]}</span>'
                f'<div class="metric-label">Due: {due}</div></div>',
                unsafe_allow_html=True
            )
    else:
        st.success("You're all caught up. No pending tasks!")

    st.caption(f"Pending reminders: {pending_reminders}")


# ============================================================
# AI ASSISTANT
# ============================================================

elif selected_page == "AI Assistant":

    section_heading(
        "TITANS INTELLIGENCE",
        "AI Assistant",
        "Chat with your locally running Ollama AI model."
    )

    model = st.selectbox(
        "Ollama model",
        ["llama3.2", "llama3.1", "mistral", "phi3", "gemma2"]
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if st.button("Clear conversation"):
        st.session_state.chat_history = []
        st.rerun()

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input("Ask TITANS anything...")

    if user_prompt:
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_prompt
        })

        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("TITANS is thinking..."):
                conversation = "\n".join(
                    f'{m["role"]}: {m["content"]}'
                    for m in st.session_state.chat_history[-10:]
                )

                answer = ask_ollama(
                    "You are TITANS AI, a helpful productivity assistant. "
                    "Give clear, accurate and useful answers.\n\n"
                    + conversation,
                    model
                )
                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })


# ============================================================
# TASK MANAGER
# ============================================================

elif selected_page == "Tasks":

    section_heading(
        "PRODUCTIVITY CONTROL",
        "Task Manager",
        "Create, prioritize and track your work."
    )

    with st.form("add_task_form", clear_on_submit=True):
        task_name = st.text_input(
            "Task name",
            placeholder="What needs to be done?"
        )

        col1, col2 = st.columns(2)

        with col1:
            priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High"]
            )

        with col2:
            due_date = st.date_input("Due date", value=date.today())

        submitted = st.form_submit_button(
            "＋ Add Task",
            use_container_width=True
        )

        if submitted:
            if task_name.strip():
                run_query(
                    """INSERT INTO tasks
                    (task, priority, due_date, completed, created_at)
                    VALUES (?, ?, ?, 0, ?)""",
                    (
                        task_name.strip(),
                        priority,
                        due_date.isoformat(),
                        datetime.now().isoformat(timespec="seconds")
                    )
                )
                st.success("Task added successfully.")
                st.rerun()
            else:
                st.warning("Please enter a task name.")

    st.divider()

    all_tasks = run_query(
        "SELECT * FROM tasks ORDER BY completed ASC, id DESC",
        fetch=True
    )

    if not all_tasks:
        st.info("No tasks yet. Add your first task above.")
    else:
        for task in all_tasks:
            with st.container(border=True):
                col1, col2, col3 = st.columns([5, 1, 1])

                with col1:
                    status = "✓" if task["completed"] else "◷"
                    st.markdown(f"**{status} {task['task']}**")
                    st.caption(
                        f"Priority: {task['priority']} • "
                        f"Due: {task['due_date'] or 'Not set'}"
                    )

                with col2:
                    if task["completed"]:
                        if st.button("Undo", key=f"undo_{task['id']}"):
                            run_query(
                                "UPDATE tasks SET completed=0 WHERE id=?",
                                (task["id"],)
                            )
                            st.rerun()
                    else:
                        if st.button("Done", key=f"done_{task['id']}"):
                            run_query(
                                "UPDATE tasks SET completed=1 WHERE id=?",
                                (task["id"],)
                            )
                            st.rerun()

                with col3:
                    if st.button("Delete", key=f"delete_task_{task['id']}"):
                        run_query(
                            "DELETE FROM tasks WHERE id=?",
                            (task["id"],)
                        )
                        st.rerun()


# ============================================================
# EMAIL STUDIO
# ============================================================

elif selected_page == "Email":

    section_heading(
        "COMMUNICATION STUDIO",
        "AI Email Assistant",
        "Generate professional email drafts with help from Ollama."
    )

    with st.form("email_form"):
        recipient = st.text_input(
            "Recipient",
            placeholder="Recipient name or email"
        )

        purpose = st.text_input(
            "Email purpose",
            placeholder="What should this email communicate?"
        )

        subject = st.text_input("Subject")

        tone = st.selectbox(
            "Writing style",
            ["Professional", "Friendly", "Formal", "Concise", "Persuasive"]
        )

        email_model = st.selectbox(
            "AI model",
            ["llama3.2", "llama3.1", "mistral", "phi3"],
            key="email_model"
        )

        generate_email = st.form_submit_button(
            "✦ Generate Email",
            use_container_width=True
        )

    if generate_email:
        if not purpose.strip():
            st.warning("Please describe the purpose of your email.")
        else:
            with st.spinner("Writing your email..."):
                prompt = f"""
                Write a {tone.lower()} email.
                Recipient: {recipient or "Recipient"}
                Subject: {subject or "Create a suitable subject"}
                Purpose: {purpose}
                Provide a useful subject line and complete email body.
                """

                generated = ask_ollama(prompt, email_model)

                st.session_state.generated_email = generated
                st.session_state.email_recipient = recipient
                st.session_state.email_subject = subject

    if st.session_state.get("generated_email"):
        st.write("### Your generated email")

        edited_email = st.text_area(
            "Edit your draft",
            value=st.session_state.generated_email,
            height=260,
            key="edited_email"
        )

        st.download_button(
            "Download email draft",
            data=edited_email,
            file_name="nexora_email_draft.txt",
            mime="text/plain",
            use_container_width=True
        )

        if st.button("Save draft to TITANS", use_container_width=True):
            run_query(
                """INSERT INTO email_drafts
                (recipient, subject, body, created_at)
                VALUES (?, ?, ?, ?)""",
                (
                    st.session_state.get("email_recipient", ""),
                    st.session_state.get("email_subject", ""),
                    edited_email,
                    datetime.now().isoformat(timespec="seconds")
                )
            )
            st.success("Email draft saved locally.")

    st.divider()
    section_heading("SAVED WORK", "Your saved email drafts")

    saved_emails = run_query(
        "SELECT * FROM email_drafts ORDER BY id DESC",
        fetch=True
    )

    if saved_emails:
        for draft in saved_emails:
            with st.expander(
                f'{draft["subject"] or "Untitled email"} — '
                f'{draft["recipient"] or "No recipient"}'
            ):
                st.write(draft["body"])
                st.download_button(
                    "Download this draft",
                    data=draft["body"],
                    file_name=f"email_draft_{draft['id']}.txt",
                    key=f"download_email_{draft['id']}"
                )
    else:
        st.caption("No saved email drafts yet.")

    st.caption("Email Studio creates and saves drafts. It does not send emails.")


# ============================================================
# MEETING PLANNER
# ============================================================

elif selected_page == "Meetings":

    section_heading(
        "SCHEDULE MANAGEMENT",
        "Meeting Planner",
        "Organize meetings and keep important details in one place."
    )

    with st.form("meeting_form", clear_on_submit=True):
        meeting_title = st.text_input(
            "Meeting title",
            placeholder="Project discussion"
        )

        col1, col2 = st.columns(2)

        with col1:
            meeting_date = st.date_input(
                "Meeting date",
                value=date.today()
            )

        with col2:
            meeting_time = st.time_input(
                "Meeting time",
                value=time(10, 0)
            )

        description = st.text_area(
            "Meeting notes",
            placeholder="Agenda, participants and discussion points..."
        )

        save_meeting = st.form_submit_button(
            "＋ Schedule Meeting",
            use_container_width=True
        )

        if save_meeting:
            if meeting_title.strip():
                run_query(
                    """INSERT INTO meetings
                    (title, meeting_date, meeting_time, description)
                    VALUES (?, ?, ?, ?)""",
                    (
                        meeting_title.strip(),
                        meeting_date.isoformat(),
                        meeting_time.strftime("%H:%M"),
                        description
                    )
                )
                st.success("Meeting saved.")
                st.rerun()
            else:
                st.warning("Please enter a meeting title.")

    st.divider()
    section_heading("YOUR CALENDAR", "Scheduled meetings")

    saved_meetings = run_query(
        "SELECT * FROM meetings ORDER BY meeting_date, meeting_time",
        fetch=True
    )

    if saved_meetings:
        for meeting in saved_meetings:
            with st.container(border=True):
                left, right = st.columns([5, 1])

                with left:
                    st.markdown(f"**⌁ {meeting['title']}**")
                    st.caption(
                        f"{meeting['meeting_date']} at "
                        f"{meeting['meeting_time']}"
                    )
                    if meeting["description"]:
                        st.write(meeting["description"])

                with right:
                    if st.button(
                        "Delete",
                        key=f"delete_meeting_{meeting['id']}"
                    ):
                        run_query(
                            "DELETE FROM meetings WHERE id=?",
                            (meeting["id"],)
                        )
                        st.rerun()
    else:
        st.info("No meetings scheduled yet.")


# ============================================================
# REMINDERS
# ============================================================

elif selected_page == "Reminders":

    section_heading(
        "PERSONAL ORGANIZER",
        "Reminders",
        "Keep track of important things you don't want to forget."
    )

    with st.form("reminder_form", clear_on_submit=True):
        reminder_title = st.text_input(
            "Reminder",
            placeholder="Prepare project presentation"
        )

        col1, col2 = st.columns(2)

        with col1:
            reminder_date = st.date_input(
                "Reminder date",
                value=date.today()
            )

        with col2:
            reminder_time = st.time_input(
                "Reminder time",
                value=time(9, 0)
            )

        save_reminder = st.form_submit_button(
            "＋ Add Reminder",
            use_container_width=True
        )

        if save_reminder:
            if reminder_title.strip():
                run_query(
                    """INSERT INTO reminders
                    (title, reminder_date, reminder_time, completed)
                    VALUES (?, ?, ?, 0)""",
                    (
                        reminder_title.strip(),
                        reminder_date.isoformat(),
                        reminder_time.strftime("%H:%M")
                    )
                )
                st.success("Reminder added.")
                st.rerun()
            else:
                st.warning("Enter a reminder first.")

    st.divider()

    all_reminders = run_query(
        "SELECT * FROM reminders ORDER BY reminder_date, reminder_time",
        fetch=True
    )

    if all_reminders:
        for reminder in all_reminders:
            with st.container(border=True):
                col1, col2, col3 = st.columns([5, 1, 1])

                with col1:
                    status = "✓" if reminder["completed"] else "◷"
                    st.markdown(f"**{status} {reminder['title']}**")
                    st.caption(
                        f"{reminder['reminder_date']} at "
                        f"{reminder['reminder_time']}"
                    )

                with col2:
                    if reminder["completed"]:
                        if st.button(
                            "Undo",
                            key=f"undo_rem_{reminder['id']}"
                        ):
                            run_query(
                                "UPDATE reminders SET completed=0 WHERE id=?",
                                (reminder["id"],)
                            )
                            st.rerun()
                    else:
                        if st.button(
                            "Done",
                            key=f"done_rem_{reminder['id']}"
                        ):
                            run_query(
                                "UPDATE reminders SET completed=1 WHERE id=?",
                                (reminder["id"],)
                            )
                            st.rerun()

                with col3:
                    if st.button(
                        "Delete",
                        key=f"delete_rem_{reminder['id']}"
                    ):
                        run_query(
                            "DELETE FROM reminders WHERE id=?",
                            (reminder["id"],)
                        )
                        st.rerun()
    else:
        st.info("No reminders yet.")

    st.caption(
        "Reminders are stored locally. They do not send automatic "
        "phone or browser notifications."
    )


# ============================================================
# PDF DOCUMENT AI
# ============================================================

elif selected_page == "Documents":

    section_heading(
        "DOCUMENT INTELLIGENCE",
        "PDF Document AI",
        "Extract text from a PDF and ask your local AI model to summarize it."
    )

    uploaded_pdf = st.file_uploader(
        "Upload a PDF document",
        type=["pdf"]
    )

    document_model = st.selectbox(
        "AI model for documents",
        ["llama3.2", "llama3.1", "mistral", "phi3"],
        key="document_model"
    )

    if uploaded_pdf:
        try:
            reader = PdfReader(uploaded_pdf)

            extracted_text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

            st.success(
                f"PDF loaded successfully — {len(reader.pages)} page(s)."
            )

            if not extracted_text.strip():
                st.warning(
                    "No selectable text was found. This PDF may contain "
                    "scanned pages. OCR is not included in this version."
                )
            else:
                with st.expander("Preview extracted text"):
                    st.text(extracted_text[:8000])

                if st.button(
                    "✦ Summarize PDF with AI",
                    use_container_width=True
                ):
                    with st.spinner("Analyzing your document..."):
                        summary = ask_ollama(
                            "Summarize this document clearly. Include its "
                            "main ideas, important points and conclusions. "
                            "Do not invent information.\n\n"
                            + extracted_text[:18000],
                            document_model
                        )
                        st.session_state.pdf_summary = summary

                if st.session_state.get("pdf_summary"):
                    st.markdown("### AI Document Summary")
                    st.markdown(st.session_state.pdf_summary)

                    st.download_button(
                        "Download summary",
                        data=st.session_state.pdf_summary,
                        file_name="nexora_pdf_summary.txt",
                        mime="text/plain"
                    )

        except Exception as error:
            st.error(f"Could not read this PDF: {error}")


# ============================================================
# ABOUT US — PREMIUM DEVELOPER TEAM
# ============================================================

elif selected_page == "About Us":

    st.markdown("""
        <div class="hero" style="text-align:center">
            <div class="section-kicker">THE PEOPLE BEHIND THE INNOVATION</div>
            <div class="hero-title">Meet Our Team</div>
            <p style="color:#cbd5e1;font-size:1.05rem">
                Four minds. One vision. A smarter future.
            </p>
            <p style="color:#94a3b8">
                Building technology that makes everyday work more
                intelligent, organized and productive.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.write("")
    section_heading("OUR DEVELOPERS", "The minds behind TITANS AI")

    team = [
        ("MA", "Md Umair Ahmed", "Project Lead"),
        ("AF", "Maaz Afridi", "Developer"),
        ("SS", "Shaik Sohail", "Developer"),
        ("MS", "Mohammed Saalim Shaikh", "Developer")
    ]

    columns = st.columns(4)

    for column, member in zip(columns, team):
        initials, name, role = member

        with column:
            st.markdown(f"""
                <div class="profile-card">
                    <div class="profile-avatar">{initials}</div>
                    <div style="font-size:1rem;font-weight:800;color:#fff">
                        {name}
                    </div>
                    <div style="color:#67e8f9;font-size:.82rem;margin-top:8px">
                        {role}
                    </div>
                    <div style="color:#94a3b8;font-size:.72rem;margin-top:12px">
                        TITANS AI TEAM
                    </div>
                </div>
            """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("""
            <div class="glass-card">
                <div class="section-kicker">OUR MISSION</div>
                <h2 style="color:#fff">Technology for everyone.</h2>
                <p style="color:#cbd5e1;line-height:1.8">
                    Our mission is to make useful AI tools easier to access
                    by bringing assistance, task management, communication
                    and document productivity together in one workspace.
                </p>
            </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
            <div class="glass-card">
                <div class="section-kicker">OUR VISION</div>
                <h2 style="color:#fff">A smarter digital future.</h2>
                <p style="color:#cbd5e1;line-height:1.8">
                    We envision a future where technology helps people
                    spend less time on repetitive work and more time
                    learning, creating and innovating.
                </p>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    section_heading("OUR PLATFORM", "What makes TITANS AI special")

    feature_cols = st.columns(3)

    features = [
        ("✦", "AI Assistance", "Local AI-powered conversations using Ollama."),
        ("✓", "Smart Productivity", "Tasks, reminders and meeting planning."),
        ("▤", "Document Intelligence", "Extract and summarize PDF text.")
    ]

    for col, feature in zip(feature_cols, features):
        icon, title, description = feature

        with col:
            st.markdown(f"""
                <div class="glass-card">
                    <div style="font-size:1.8rem">{icon}</div>
                    <h3 style="color:#fff">{title}</h3>
                    <p style="color:#94a3b8">{description}</p>
                </div>
            """, unsafe_allow_html=True)


# ============================================================
# PREMIUM FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:15px 0 5px 0">
    <div style="
        font-size:1.25rem;
        font-weight:900;
        letter-spacing:3px;
        background:linear-gradient(90deg,#c084fc,#22d3ee);
        -webkit-background-clip:text;
        -webkit-text-fill-color:transparent;">
        ✦ TITANS AI
    </div>
    <p style="color:#64748b;font-size:.75rem">
        Intelligent Workspace • Built with Python and Streamlit
    </p>
    <p style="color:#475569;font-size:.7rem">
        SA01 Project
    </p>
</div>
""", unsafe_allow_html=True)
