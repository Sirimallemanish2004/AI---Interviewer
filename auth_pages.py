from pathlib import Path
import uuid

import streamlit as st

from auth_service import authenticate_account, create_account


_CSS_PATH = Path(__file__).with_name("auth.css")


def _activate_account(account: dict[str, str]) -> None:
    st.session_state["auth_user"] = account
    st.session_state["demo_owner_id"] = None
    st.session_state["auth_view"] = "dashboard"
    st.session_state["step"] = "details"
    st.session_state["auth_error"] = ""


def _login() -> None:
    email = st.session_state.get("login_email", "")
    password = st.session_state.get("login_password", "")
    account = authenticate_account(email, password)
    if account is None:
        st.session_state["auth_error"] = "Email or password is incorrect."
        st.session_state["auth_password_reset_pending"] = True
        return
    _activate_account(account)


def _signup() -> None:
    email = st.session_state.get("signup_email", "")
    password = st.session_state.get("signup_password", "")
    confirmation = st.session_state.get("signup_confirm_password", "")
    if password != confirmation:
        st.session_state["auth_error"] = "Your passwords do not match."
        st.session_state["auth_password_reset_pending"] = True
        return
    try:
        account = create_account(email, password)
    except ValueError as exc:
        st.session_state["auth_error"] = str(exc)
        st.session_state["auth_password_reset_pending"] = True
        return
    _activate_account(account)


def _show_signup() -> None:
    st.session_state["auth_error"] = ""
    st.session_state["signup_email"] = st.session_state.get("login_email", "")
    st.session_state["auth_password_reset_pending"] = True
    st.session_state["auth_view"] = "signup"


def _show_login() -> None:
    st.session_state["auth_error"] = ""
    st.session_state["login_email"] = st.session_state.get("signup_email", "")
    st.session_state["auth_password_reset_pending"] = True
    st.session_state["auth_view"] = "login"


def _render_shell(mode: str) -> None:
    css = _CSS_PATH.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    st.markdown('<div class="auth-page-marker"></div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown(
            """
            <section class="auth-brand-panel">
              <div class="auth-brand-lockup">
                <span class="auth-brand-icon">AI</span>
                <span>Interview<span class="auth-brand-light">er</span></span>
              </div>
              <div class="auth-brand-copy">
                <span class="auth-eyebrow">PRACTICE WITH PURPOSE</span>
                <h1>Show up ready<br>for what’s next.</h1>
                <p>Build confidence with focused interview practice, useful feedback, and a clear picture of what to work on next.</p>
              </div>
              <div class="auth-brand-foot">A private space for your interview practice.</div>
            </section>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown('<div class="auth-card-marker"></div>', unsafe_allow_html=True)
        if mode == "signup":
            st.markdown(
                '<div class="auth-heading"><span class="auth-eyebrow">GET STARTED</span>'
                '<h2>Create your account</h2><p>Set up your account to keep your interview practice and reports together.</p></div>',
                unsafe_allow_html=True,
            )
            if st.session_state.get("auth_error"):
                st.error(st.session_state["auth_error"])
            with st.form("signup_form"):
                st.text_input("Email address", key="signup_email", placeholder="you@example.com", max_chars=254)
                st.text_input("Password", type="password", key="signup_password", placeholder="At least 8 characters", max_chars=128)
                st.text_input("Confirm password", type="password", key="signup_confirm_password", max_chars=128)
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
            if submitted:
                _signup()
                st.rerun()
            if st.button("Already have an account? Log in", use_container_width=True, key="signup_login_button"):
                _show_login()
                st.rerun()
            st.markdown(
                '<div class="auth-note">Email verification is not enabled. Use an email address you can access.</div>',
                unsafe_allow_html=True,
            )
            if st.button("Back to home", key="signup_home_button"):
                st.session_state["auth_view"] = "landing"
                st.rerun()
        else:
            st.markdown(
                '<div class="auth-heading"><span class="auth-eyebrow">WELCOME BACK</span>'
                '<h2>Log in to continue</h2><p>Your next confident interview starts here.</p></div>',
                unsafe_allow_html=True,
            )
            if st.session_state.get("auth_error"):
                st.error(st.session_state["auth_error"])
            with st.form("login_form"):
                st.text_input("Email address", key="login_email", placeholder="you@example.com", max_chars=254)
                st.text_input("Password", type="password", key="login_password", max_chars=128)
                submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)
            if submitted:
                _login()
                st.rerun()
            if st.button("Create account", use_container_width=True, key="login_signup_button"):
                _show_signup()
                st.rerun()
            st.caption("First time here? Create an account before logging in.")
            st.markdown(
                '<div class="auth-divider"><span>OR</span></div>'
                '<div class="auth-note">Explore the interview flow without creating an account.</div>',
                unsafe_allow_html=True,
            )
            if st.button("Try the demo", key="login_demo_button"):
                st.session_state["demo_owner_id"] = str(uuid.uuid4())
                st.session_state["auth_view"] = "dashboard"
                st.session_state["step"] = "details"
                st.rerun()
            if st.button("Back to home", key="login_home_button"):
                st.session_state["auth_view"] = "landing"
                st.rerun()


def render_login_page() -> None:
    _render_shell("login")


def render_signup_page() -> None:
    _render_shell("signup")
