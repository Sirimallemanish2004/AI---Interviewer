import json
import os
import uuid

import streamlit as st
from dotenv import load_dotenv

from ai_helpers import GroqInterviewAssistant, extract_pdf_text
from auth_pages import render_login_page, render_signup_page
from auth_service import init_auth_database
from landing_page import render_landing_page
from utils import (
    calculate_overall_score,
    create_database,
    create_report,
    delete_session,
    get_history,
    save_interview,
    env,
)

load_dotenv()

st.set_page_config(
    page_title="AI Interviewer",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="expanded",
)

create_database()
init_auth_database()


def init_state():
    defaults = {
        "step": "home",
        "auth_view": "landing",
        "auth_user": None,
        "demo_owner_id": None,
        "auth_error": "",
        "auth_password_reset_pending": False,
        "candidate_name": "",
        "target_role": "",
        "experience_level": "Fresher",
        "interview_focus": "mixed",
        "mode": "text",
        "resume_text": "",
        "resume_profile": None,
        "questions": [],
        "answers": [],
        "current_question": 0,
        "session_id": None,
        "report": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()

if st.session_state.auth_user or st.session_state.auth_password_reset_pending:
    for key in ("login_password", "signup_password", "signup_confirm_password"):
        if key in st.session_state:
            del st.session_state[key]
    st.session_state.auth_password_reset_pending = False

requested_view = st.query_params.get("go")
if requested_view:
    if requested_view == "demo" and not st.session_state.auth_user:
        st.session_state.demo_owner_id = str(uuid.uuid4())
        st.session_state.auth_view = "dashboard"
        st.session_state.step = "details"
    elif requested_view in ("login", "signup", "dashboard"):
        if st.session_state.auth_user or st.session_state.demo_owner_id:
            st.session_state.auth_view = "dashboard"
            st.session_state.step = "details"
        else:
            st.session_state.auth_view = "login" if requested_view == "dashboard" else requested_view
    elif requested_view == "landing" and not (
        st.session_state.auth_user or st.session_state.demo_owner_id
    ):
        st.session_state.auth_view = "landing"
    del st.query_params["go"]


def reset_interview():
    interview_defaults = {
        "candidate_name": "",
        "target_role": "",
        "experience_level": "Fresher",
        "interview_focus": "mixed",
        "mode": "text",
        "resume_text": "",
        "resume_profile": None,
        "questions": [],
        "answers": [],
        "current_question": 0,
        "session_id": None,
        "report": None,
    }
    for key in list(st.session_state.keys()):
        if key.startswith("answer_") or key == "resume_upload":
            del st.session_state[key]
    for key, value in interview_defaults.items():
        st.session_state[key] = value
    st.session_state.step = "details"


def active_owner_id():
    account = st.session_state.auth_user
    if account:
        return account["id"]
    return st.session_state.demo_owner_id


def leave_account():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_state()


def home_page():
    render_landing_page()


def details_page():
    st.title("Candidate details")
    st.write("Tell us who you are and the role you are preparing for.")
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.candidate_name = st.text_input("Full name", value=st.session_state.candidate_name)
    with col2:
        st.session_state.target_role = st.text_input("Target role", value=st.session_state.target_role, placeholder="Python Developer")
    col1, col2 = st.columns(2)
    levels = ["Fresher", "0–2 years", "3–5 years", "5+ years"]
    with col1:
        st.session_state.experience_level = st.selectbox(
            "Experience level",
            levels,
            index=levels.index(st.session_state.experience_level),
        )
    focuses = ["mixed", "technical", "behavioural"]
    with col2:
        st.session_state.interview_focus = st.selectbox(
            "Interview focus",
            focuses,
            index=focuses.index(st.session_state.interview_focus),
        )
    if st.button("Continue", type="primary"):
        name = st.session_state.candidate_name.strip()
        role = st.session_state.target_role.strip()
        if len(name) < 2 or len(name) > 100:
            st.error("Name must be between 2 and 100 characters.")
        elif not role:
            st.error("Target role is required.")
        else:
            st.session_state.candidate_name = name
            st.session_state.target_role = role
            st.session_state.step = "resume"
            st.rerun()


def review_profile(profile):
    col1, col2 = st.columns(2)
    sections = [
        ("Skills", profile.get("skills", [])),
        ("Education", profile.get("education", [])),
        ("Projects", profile.get("projects", [])),
        ("Experience", profile.get("experience", [])),
        ("Certifications", profile.get("certifications", [])),
    ]
    for index, (title, values) in enumerate(sections):
        target = col1 if index % 2 == 0 else col2
        with target:
            st.subheader(title)
            if values:
                st.write("\n".join(f"- {value}" for value in values))
            else:
                st.caption("Not detected")
    uncertainties = profile.get("uncertainties", [])
    if uncertainties:
        st.info("Review notes: " + " ".join(uncertainties))


def resume_page():
    st.title("Upload resume")
    if not env("GROQ_API_KEY"):
        st.error(
            "Groq is not configured. In Streamlit Cloud, add GROQ_API_KEY under "
            "App settings > Secrets, then restart the app."
        )
        return
    st.caption("Only text-based PDF resumes are supported. Maximum 5 MB.")
    uploaded = st.file_uploader("PDF resume", type=["pdf"], key="resume_upload")
    if uploaded:
        max_size = int(os.getenv("MAX_RESUME_SIZE_MB", "5")) * 1024 * 1024
        if uploaded.size > max_size:
            st.error("The resume exceeds the configured size limit.")
        elif uploaded.getvalue()[:4] != b"%PDF":
            st.error("The uploaded file is not a valid PDF.")
        else:
            with st.spinner("Extracting resume text..."):
                try:
                    text, truncated = extract_pdf_text(uploaded.getvalue())
                except ValueError as exc:
                    st.error(str(exc))
                    return
            st.session_state.resume_text = text
            if truncated:
                st.warning("Resume text was limited to the first 12,000 characters.")
            with st.spinner("Creating resume profile..."):
                profile = GroqInterviewAssistant().parse_resume(text)
            st.session_state.resume_profile = profile
            st.success("Resume processed.")
            review_profile(profile)
            if st.button("Continue to interview setup", type="primary"):
                st.session_state.step = "setup"
                st.rerun()


def setup_page():
    st.title("Choose interview mode")
    if not env("GROQ_API_KEY"):
        st.error(
            "Groq is not configured. Add GROQ_API_KEY under Streamlit Cloud "
            "App settings > Secrets, then restart the app."
        )
        return
    st.write("Six questions by default: technical, resume/project, problem-solving, and behavioural.")
    col1, col2 = st.columns(2)
    with col1:
        if st.button(
            "Text interview",
            use_container_width=True,
            type="primary" if st.session_state.mode == "text" else "secondary",
        ):
            st.session_state.mode = "text"
            st.rerun()
    with col2:
        if st.button(
            "Video interview",
            use_container_width=True,
            type="primary" if st.session_state.mode == "video" else "secondary",
        ):
            st.session_state.mode = "video"
            st.rerun()
    st.caption("Text mode is fully supported. Video mode uses the configured Beyond Presence session integration.")
    if st.button("Start Interview", type="primary"):
        with st.spinner("Preparing your interview questions..."):
            questions = GroqInterviewAssistant().generate_questions(
                st.session_state.target_role,
                st.session_state.experience_level,
                st.session_state.interview_focus,
                st.session_state.resume_profile or {},
            )
        st.session_state.questions = questions
        st.session_state.answers = []
        st.session_state.current_question = 0
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.step = "interview"
        st.rerun()


def complete_interview():
    if not st.session_state.answers:
        st.warning("Answer at least one question before generating a final report.")
        return
    score, category_scores = calculate_overall_score(st.session_state.answers)
    report = create_report(
        st.session_state.session_id,
        st.session_state.candidate_name,
        st.session_state.target_role,
        st.session_state.answers,
        score,
        category_scores,
    )
    report["mode"] = st.session_state.mode
    st.session_state.report = report
    owner_id = active_owner_id()
    if not owner_id:
        st.error("Your session is no longer active. Please sign in or start the demo again.")
        return
    save_interview(report, owner_id)
    st.session_state.step = "results"
    st.rerun()


def interview_page():
    from avatar import render_avatar_status

    st.title(f"{st.session_state.target_role} interview")
    total = len(st.session_state.questions)
    index = st.session_state.current_question
    if index >= total:
        complete_interview()
        return
    if st.session_state.mode == "video":
        render_avatar_status(st.session_state.session_id)

    st.progress(index / total, text=f"Question {index + 1} of {total}")
    question = st.session_state.questions[index]
    st.markdown(f"### {question['question_text']}")
    answer = st.text_area(
        "Your answer",
        key=f"answer_{index}",
        height=180,
        max_chars=int(os.getenv("MAX_ANSWER_LENGTH", "5000")),
        placeholder="Explain your reasoning and include a concrete example...",
    )
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("Submit answer", type="primary"):
            if not answer.strip():
                st.error("Please enter an answer.")
            else:
                with st.spinner("Evaluating your answer..."):
                    evaluation = GroqInterviewAssistant().evaluate_answer(question, answer.strip())
                st.session_state.answers.append({
                    "question": question,
                    "answer": answer.strip(),
                    "evaluation": evaluation,
                })
                st.session_state.current_question += 1
                st.rerun()
    with col2:
        if st.button("End interview"):
            complete_interview()


def results_page():
    st.title("Interview report")
    report = st.session_state.report
    if not report:
        st.info("No report is loaded.")
        return
    col1, col2 = st.columns([1, 3])
    with col1:
        st.metric("Overall score", f"{report['overall_score']:.1f} / 100")
    with col2:
        st.write(report["summary"])
    st.subheader("Category scores")
    categories = report["category_scores"]
    category_columns = st.columns(max(len(categories), 1))
    for column, (category, score) in zip(category_columns, categories.items()):
        column.metric(category.replace("_", " ").title(), f"{score:.1f} / 5")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Strengths")
        for item in report["strengths"]:
            st.write(f"- {item}")
    with col2:
        st.subheader("Improvement areas")
        for item in report["improvement_areas"]:
            st.write(f"- {item}")
    st.subheader("Practice plan")
    for item in report["practice_plan"]:
        st.write(f"- {item}")
    st.subheader("Answer feedback")
    for item in report["answer_feedback"]:
        with st.expander(item["question"]):
            st.write("**Your answer:**", item["answer"])
            if item["strengths"]:
                st.write("**Strengths:** " + "; ".join(item["strengths"]))
            if item["gaps"]:
                st.write("**Gaps:** " + "; ".join(item["gaps"]))
            st.write("**Improvement:**", item["improvement_suggestion"])
            st.caption(f"Confidence: {item['confidence']}")
    st.caption(report["disclaimer"])
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Start another interview"):
            reset_interview()
            st.rerun()
    with col2:
        st.download_button(
            "Download JSON report",
            data=json.dumps(report, indent=2),
            file_name=f"interview-{report['session_id']}.json",
            mime="application/json",
        )


def history_page():
    st.title("Interview history")
    owner_id = active_owner_id()
    if not owner_id:
        st.error("Your session is no longer active. Please sign in or start the demo again.")
        return
    history = get_history(owner_id)
    if not history:
        st.info("No completed interviews yet.")
        return
    for item in history:
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
        col1.write(f"**{item['target_role']}** — {item['mode']} — Completed")
        col2.write(f"{item['overall_score']:.1f}/100")
        if col3.button("Open", key=f"open-{item['session_id']}"):
            st.session_state.report = json.loads(item["report_json"])
            st.session_state.step = "results"
            st.rerun()
        if col4.button("Delete", key=f"delete-{item['session_id']}"):
            delete_session(item["session_id"], owner_id)
            st.rerun()


if st.session_state.auth_user or st.session_state.demo_owner_id:
    st.session_state.auth_view = "dashboard"
    if st.session_state.step == "home":
        st.session_state.step = "details"
    with st.sidebar:
        st.header("AI Interviewer")
        if st.session_state.auth_user:
            st.caption(st.session_state.auth_user["email"])
        else:
            st.info("Demo mode — your reports are private to this session.")
        if st.button("New interview"):
            reset_interview()
            st.rerun()
        if st.button("History"):
            st.session_state.step = "history"
            st.rerun()
        if st.button("Sign out" if st.session_state.auth_user else "Exit demo"):
            leave_account()
            st.rerun()


pages = {
    "details": details_page,
    "resume": resume_page,
    "setup": setup_page,
    "interview": interview_page,
    "results": results_page,
    "history": history_page,
}
if st.session_state.auth_view == "login":
    render_login_page()
elif st.session_state.auth_view == "signup":
    render_signup_page()
elif st.session_state.auth_user or st.session_state.demo_owner_id:
    pages.get(st.session_state.step, details_page)()
else:
    home_page()
