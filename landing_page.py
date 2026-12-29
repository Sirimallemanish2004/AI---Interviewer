from pathlib import Path

import streamlit as st


_DASHBOARD_URL = "?go=login"
_DEMO_URL = "?go=demo"
_CSS_PATH = Path(__file__).with_name("landing.css")

_ICONS = {
    "resume": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3.75h7l4 4v12.5H7a2 2 0 0 1-2-2v-12.5a2 2 0 0 1 2-2Z"/><path d="M14 3.75v4h4M8.5 12h7M8.5 15.5h7"/></svg>',
    "video": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="12" height="14" rx="2.5"/><path d="m15.5 10 5-3v10l-5-3"/></svg>',
    "feedback": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5.5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-7l-5 3v-3H5a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2Z"/><path d="m8 12 2.5 2.5L16 9"/></svg>',
    "plan": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5.5h14a2 2 0 0 1 2 2v11H3v-11a2 2 0 0 1 2-2Z"/><path d="M8 3.5v4M16 3.5v4M3 9.5h18M7.5 13h3M7.5 16h6"/></svg>',
    "target": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1"/></svg>',
    "spark": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 3 1.6 6.4L20 11l-6.4 1.6L12 19l-1.6-6.4L4 11l6.4-1.6L12 3Z"/><path d="m19 16 .7 2.3L22 19l-2.3.7L19 22l-.7-2.3L16 19l2.3-.7L19 16Z"/></svg>',
    "briefcase": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7.5" width="18" height="13" rx="2"/><path d="M8 7.5V5.8a1.8 1.8 0 0 1 1.8-1.8h4.4A1.8 1.8 0 0 1 16 5.8v1.7M3 12.5h18M10 12.5v2h4v-2"/></svg>',
    "book": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5v-16Z"/><path d="M4 17.5A2.5 2.5 0 0 1 6.5 15H20M8 7h8M8 10.5h6"/></svg>',
    "arrow": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 10h12m-5-5 5 5-5 5"/></svg>',
}


def _icon(name: str, class_name: str = "icon") -> str:
    return f'<span class="{class_name}">{_ICONS[name]}</span>'


def _emit(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def _render_header() -> None:
    brand, navigation = st.columns([1.1, 2.2])
    with brand:
        _emit(
            """
          <div class="landing-brand-marker"></div>
          <a class="wordmark" href="#top" aria-label="AI Interviewer home">
            <span class="brand-mark" aria-hidden="true">
              <svg viewBox="0 0 36 36"><path d="M7 8.5A4.5 4.5 0 0 1 11.5 4h13A4.5 4.5 0 0 1 29 8.5v10a4.5 4.5 0 0 1-4.5 4.5h-6l-7 5v-5A4.5 4.5 0 0 1 7 18.5v-10Z"/><path d="m18 8.5 1.2 4.1 4.1 1.2-4.1 1.2L18 19l-1.2-4-4.1-1.2 4.1-1.2L18 8.5Z"/></svg>
            </span>
            <span>AI <b>Interviewer</b></span>
          </a>
            """
        )
    with navigation:
        _emit(
            """
          <div class="landing-nav-marker"></div>
          <nav class="desktop-nav" aria-label="Main navigation">
            <a href="#top">Home</a>
            <a href="#how-it-works">How It Works</a>
            <a href="#features">Features</a>
            <a href="#why-ai-interviewer">Why AI Interviewer</a>
          </nav>
          <details class="mobile-menu">
            <summary aria-label="Open navigation menu"><span></span><span></span><span></span></summary>
            <nav aria-label="Mobile navigation">
              <a href="#top">Home</a>
              <a href="#how-it-works">How It Works</a>
              <a href="#features">Features</a>
              <a href="#why-ai-interviewer">Why AI Interviewer</a>
              <a href="#who-its-for">About</a>
            </nav>
          </details>
            """
        )


def _render_hero() -> None:
    _emit(
        f"""
        <section class="hero-section landing-section" id="top">
          <div class="hero-copy">
            <div class="eyebrow"><span class="eyebrow-dot"></span> Your next interview starts here</div>
            <h1>Don't Just Prepare for Interviews.<br><span>Master Them.</span></h1>
            <p class="hero-description">Meet your personal AI interviewer. Upload your resume, choose your dream job role, and experience a realistic 5-minute interview tailored to your skills. Get honest feedback, discover missing skills, and know exactly what to improve.</p>
            <div class="hero-actions">
              <a class="button button-primary" href="{_DASHBOARD_URL}">Start Your Interview <span>→</span></a>
              <a class="button button-demo" href="{_DEMO_URL}">Try Demo <span>↗</span></a>
              <a class="button button-quiet" href="#how-it-works">Explore How It Works <span>↓</span></a>
            </div>
            <div class="trust-points">
              <span><i>✓</i> 5-Minute Mock Interviews</span>
              <span><i>✓</i> Resume-Based Questions</span>
              <span><i>✓</i> Personalised AI Feedback</span>
            </div>
          </div>
          <div class="hero-art" aria-label="Illustrative AI interview interface preview">
            <div class="preview-glow"></div>
            <div class="interview-window">
              <div class="window-topbar">
                <div class="window-dots"><i></i><i></i><i></i></div>
                <span>Interview room</span>
                <span class="secure-mark">● Secure session</span>
              </div>
              <div class="interview-preview-body">
                <div class="preview-main">
                  <div class="preview-status"><span class="live-dot"></span> AI Interviewer Active <span class="preview-timer">04:32</span></div>
                  <div class="avatar-stage">
                    <div class="avatar-orbit orbit-one"></div><div class="avatar-orbit orbit-two"></div>
                    <div class="avatar-figure"><div class="avatar-hair"></div><div class="avatar-face"><i class="avatar-eye left"></i><i class="avatar-eye right"></i><i class="avatar-smile"></i></div><div class="avatar-neck"></div><div class="avatar-jacket"></div></div>
                    <div class="avatar-caption"><span class="sound-bars"><i></i><i></i><i></i><i></i></span> AI Interviewer</div>
                  </div>
                  <div class="question-preview">
                    <span class="question-kicker">QUESTION 02 <i>·</i> PROJECT DISCUSSION</span>
                    <p>Tell me about a project where you used Python to solve a real problem.</p>
                    <div class="mini-progress"><i></i></div>
                    <div class="mini-progress-label"><span>Interview progress</span><b>2 of 6</b></div>
                  </div>
                </div>
                <div class="preview-side">
                  <div class="side-label">YOUR SESSION</div>
                  <div class="side-profile"><span class="profile-avatar">JD</span><span><b>Candidate</b><small>Python Developer</small></span></div>
                  <div class="side-divider"></div>
                  <div class="side-meta"><span>Interview mode</span><b><i class="mode-dot"></i> Video interview</b></div>
                  <div class="side-meta"><span>Questions</span><b>6 planned</b></div>
                  <div class="side-help">Take a breath. This is your space to practise.</div>
                </div>
              </div>
            </div>
            <div class="resume-badge">{_icon("resume", "badge-icon")} Personalised for Your Resume</div>
            <div class="analysis-card">
              <div class="analysis-heading"><span class="analysis-icon">{_icon("spark")}</span><span><b>Answer Analysis</b><small>Illustrative preview</small></span><span class="analysis-menu">···</span></div>
              <div class="analysis-row"><span>Technical Knowledge</span><b>85<span>/100</span></b><i><em style="width:85%"></em></i></div>
              <div class="analysis-row"><span>Communication</span><b>78<span>/100</span></b><i><em style="width:78%"></em></i></div>
              <div class="analysis-row"><span>Problem Solving</span><b>90<span>/100</span></b><i><em style="width:90%"></em></i></div>
            </div>
          </div>
        </section>
        """
    )


def _render_value_strip() -> None:
    items = [
        ("resume", "Resume-Aware Questions"),
        ("video", "Realistic AI Interviews"),
        ("feedback", "Answer-by-Answer Feedback"),
        ("plan", "Personalised Improvement Plan"),
    ]
    cards = "".join(
        f'<div class="value-item">{_icon(icon, "value-icon")}<span>{label}</span></div>'
        for icon, label in items
    )
    _emit(
        f"""
        <section class="value-strip landing-section" aria-label="Product benefits">
          <p>Everything you need to walk into your next interview confidently</p>
          <div class="value-grid">{cards}</div>
        </section>
        """
    )


def _render_problem() -> None:
    cards = [
        ("target", "Generic Questions Don't Know You", "Most interview preparation platforms ask the same questions to everyone. Your projects, skills, and experience deserve more personalised questions."),
        ("feedback", "Practising Without Feedback", "Answering questions alone doesn't tell you what you did well, what you missed, or how you can improve."),
        ("plan", "Not Knowing What to Learn Next", "Candidates often struggle to identify which skills are missing from their resumes and which projects would make them more job-ready."),
    ]
    items = "".join(
        f'<article class="problem-card"><div class="tile-icon">{_icon(icon)}</div><h3>{title}</h3><p>{body}</p></article>'
        for icon, title, body in cards
    )
    _emit(
        f"""
        <section class="content-section problem-section landing-section" id="why-ai-interviewer">
          <div class="section-heading">
            <span class="section-kicker">A better kind of preparation</span>
            <h2>Preparing for Interviews<br><span>Shouldn't Feel Like Guesswork.</span></h2>
            <p>Reading interview questions is easy. Knowing whether you're actually interview-ready is another story.</p>
          </div>
          <div class="problem-grid">{items}</div>
        </section>
        """
    )


def _step_visual(number: int) -> str:
    previews = {
        1: '<div class="mini-form"><span>Full name</span><b>Jordan Davis</b><span>Target role</span><b>Product Analyst <i>⌄</i></b></div>',
        2: '<div class="mini-file"><span class="pdf-icon">PDF</span><span><b>Jordan_Davis_Resume.pdf</b><small>Uploaded securely · 1.8 MB</small></span><i class="file-check">✓</i></div>',
        3: '<div class="mini-video"><div class="mini-avatar"><i></i></div><div class="mini-chat"><span>AI INTERVIEWER</span><b>Walk me through a project you are proud of.</b><i>● ● ●</i></div></div>',
        4: '<div class="mini-score"><div class="mini-score-ring">82<small>/100</small></div><div><b>Strong foundation</b><span>Clear communication</span><span>Thoughtful examples</span></div></div>',
    }
    return previews[number]


def _render_how_it_works() -> None:
    steps = [
        ("01", "Tell Us About Yourself", "Enter your name and the job role you're preparing for. Your interview experience starts with your career goals."),
        ("02", "Upload Your Resume", "Upload your PDF resume. Our AI analyses your skills, projects, education, and experience to understand your profile."),
        ("03", "Face Your AI Interviewer", "Choose between a text interview or an interactive video interview with an AI avatar. Answer role-specific questions in a realistic five-minute session."),
        ("04", "Get Your Personalised Scorecard", "Receive your overall score, detailed feedback for every answer, missing skills, and one project recommendation to improve your profile."),
    ]
    cards = "".join(
        f'<article class="step-card"><div class="step-top"><span class="step-number">{number}</span><span class="step-line"></span></div><div class="step-visual step-visual-{index}">{_step_visual(index)}</div><h3>{title}</h3><p>{body}</p></article>'
        for index, (number, title, body) in enumerate(steps, start=1)
    )
    _emit(
        f"""
        <section class="content-section how-section landing-section" id="how-it-works">
          <div class="section-heading">
            <span class="section-kicker">Simple by design</span>
            <h2>From Resume to Interview-Ready<br><span>in Four Simple Steps.</span></h2>
            <p>Your entire practice session takes just five minutes.</p>
          </div>
          <div class="steps-grid">{cards}</div>
        </section>
        """
    )


def _render_features() -> None:
    feature_markup = [
        ("resume", "Resume-Powered Intelligence", "Your resume isn't just uploaded and forgotten. Our AI uses your skills, projects, and experience to create questions that are relevant to your actual profile.", '<div class="feature-resume"><span class="feature-doc">PDF</span><span><b>Resume insights</b><small>Python · SQL · 2 projects</small></span><i>✓</i></div><div class="feature-resume-line"></div><div class="feature-resume-foot">Questions grounded in your profile</div>'),
        ("video", "Choose Your Interview Style", "Practise through a text-based conversation or experience a video interview with an AI avatar. Prepare in the way that works best for you.", '<div class="style-choices"><div><span class="style-glyph">{}</span><b>Text</b><small>Take your time</small></div><div class="style-selected"><span class="style-glyph">{}</span><b>Video</b><small>Practice out loud</small></div></div>'.format(_icon("feedback"), _icon("video"))),
        ("feedback", "Feedback for Every Answer", "Understand exactly how you performed. Get individual feedback, identify strong answers, and discover where your responses need improvement.", '<div class="feature-quote"><span>ANSWER FEEDBACK</span><b>“You clearly explained the project goal.”</b><small>Try adding how you measured the result.</small><i><em></em></i></div>'),
        ("plan", "Know What's Missing", "Discover the important skills missing from your resume for your target role and receive one personalised project recommendation to strengthen your portfolio.", '<div class="skill-chips"><span>Role skills</span><b>SQL</b><b>REST APIs</b><b>Testing</b></div><div class="project-suggestion"><span>PROJECT IDEA</span><b>Build a portfolio project</b><small>Based on your target role</small></div>'),
    ]
    items = "".join(
        f'<article class="feature-card"><div class="feature-visual feature-visual-{index}">{visual}</div><div class="feature-copy"><span class="feature-icon">{_icon(icon)}</span><h3>{title}</h3><p>{body}</p></div></article>'
        for index, (icon, title, body, visual) in enumerate(feature_markup, start=1)
    )
    _emit(
        f"""
        <section class="content-section features-section landing-section" id="features">
          <div class="section-heading">
            <span class="section-kicker">Made for your next step</span>
            <h2>More Than a Mock Interview.<br><span>Your Personal Career Coach.</span></h2>
            <p>Every feature is designed to help you understand where you stand and what to improve.</p>
          </div>
          <div class="features-grid">{items}</div>
        </section>
        """
    )


def _render_scorecard() -> None:
    category_scores = [
        ("Technical Knowledge", 85),
        ("Communication", 78),
        ("Problem Solving", 90),
        ("Resume Relevance", 80),
    ]
    categories = "".join(
        f'<div class="score-category"><span>{name}</span><div class="score-track"><i style="width:{score}%"></i></div><b>{score}</b></div>'
        for name, score in category_scores
    )
    _emit(
        """
        <section class="scorecard-section landing-section">
          <div class="scorecard-intro">
            <span class="section-kicker">Clarity after every session</span>
            <h2>Don't Just Finish an Interview.<br><span>Understand Your Performance.</span></h2>
            <p>Your interview ends with a clear picture of what you're doing right and what to work on next.</p>
            <div class="scorecard-points"><span>✓ Answer-by-answer insights</span><span>✓ Clear next steps</span><span>✓ A plan built around your goals</span></div>
          </div>
          <div class="scorecard-mock" aria-label="Illustrative scorecard preview, not a real candidate result">
            <div class="scorecard-top"><div><span class="dashboard-label">PRACTICE SUMMARY</span><h3>Your interview scorecard</h3></div><span class="sample-label">ILLUSTRATIVE PREVIEW</span></div>
            <div class="scorecard-overview">
              <div class="overall-ring"><div><b>82</b><span>/100</span></div></div>
              <div class="overall-copy"><span class="performance-pill"><i></i> Strong Foundation</span><h4>A solid start with room to grow.</h4><p>Use your clear examples as a base. Add more detail about decisions and outcomes.</p></div>
              <div class="score-breakdown"><span class="dashboard-label">PERFORMANCE BY SKILL</span>__CATEGORIES__</div>
            </div>
            <div class="scorecard-details">
              <article class="feedback-box"><span class="dashboard-label">ANSWER FEEDBACK</span><div class="feedback-good"><i>✓</i><div><b>What you did well</b><p>Explained your project objective clearly and demonstrated a good understanding of Python.</p></div></div><div class="feedback-improve"><i>↗</i><div><b>What you can improve</b><p>Explain the evaluation metrics you used and why you selected them.</p></div></div></article>
              <article class="skills-box"><span class="dashboard-label">SKILLS TO DEVELOP</span><div class="skill-list"><span>REST API Development</span><span>SQL Query Optimisation</span><span>Unit Testing</span></div><div class="project-box"><span class="project-tag">PERSONALISED PROJECT RECOMMENDATION</span><b>AI-Powered Resume Analyzer</b><p>Build a project that extracts resume skills and matches candidates to job requirements.</p></div></article>
            </div>
          </div>
        </section>
        """
        .replace("__CATEGORIES__", categories)
    )


def _render_audience() -> None:
    people = [
        ("book", "Fresh Graduates", "Practise your first technical interview and build confidence before entering the job market."),
        ("briefcase", "Job Seekers", "Prepare for your next career move with role-specific questions and actionable feedback."),
        ("spark", "Career Switchers", "Understand the skills required for your target role and identify what you need to learn next."),
    ]
    items = "".join(
        f'<article class="audience-card"><span class="audience-icon">{_icon(icon)}</span><h3>{title}</h3><p>{body}</p><a href="{_DASHBOARD_URL}" aria-label="Start interview as {title}">Get started <span>→</span></a></article>'
        for icon, title, body in people
    )
    _emit(
        f"""
        <section class="content-section audience-section landing-section" id="who-its-for">
          <div class="section-heading">
            <span class="section-kicker">A little practice goes a long way</span>
            <h2>Built for Students.<br><span>Designed for Your Next Opportunity.</span></h2>
          </div>
          <div class="audience-grid">{items}</div>
        </section>
        """
    )


def _render_final_cta() -> None:
    _emit(
        f"""
        <section class="final-cta landing-section">
          <div class="cta-mark" aria-hidden="true">{_icon("spark")}</div>
          <span class="cta-kicker">Your next step starts with practice</span>
          <h2>Your Next Interview Could Be<br>Your <span>Best One Yet.</span></h2>
          <p>Five minutes of practice. Honest feedback. A clearer path forward.</p>
          <a class="button button-white" href="{_DASHBOARD_URL}">Start Your Free Interview <span>→</span></a>
          <small>No complicated setup. Just your resume, your target role, and five minutes.</small>
        </section>
        """
    )


def _render_footer() -> None:
    _emit(
        f"""
        <footer class="landing-footer">
          <div class="footer-main">
            <div class="footer-brand">
              <a class="wordmark" href="#top"><span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 36 36"><path d="M7 8.5A4.5 4.5 0 0 1 11.5 4h13A4.5 4.5 0 0 1 29 8.5v10a4.5 4.5 0 0 1-4.5 4.5h-6l-7 5v-5A4.5 4.5 0 0 1 7 18.5v-10Z"/><path d="m18 8.5 1.2 4.1 4.1 1.2-4.1 1.2L18 19l-1.2-4-4.1-1.2 4.1-1.2L18 8.5Z"/></svg></span><span>AI <b>Interviewer</b></span></a>
              <p>Helping students prepare smarter, practise better, and walk into interviews with confidence.</p>
            </div>
            <nav class="footer-links" aria-label="Footer navigation">
              <a href="#top">Home</a><a href="#how-it-works">How It Works</a><a href="#features">Features</a><a href="{_DASHBOARD_URL}">Log in <span>→</span></a>
            </nav>
          </div>
          <div class="footer-bottom"><span>© 2026 AI Interviewer. Built to help you become interview-ready.</span><span>AI-generated feedback is for interview practice and educational purposes.</span></div>
        </footer>
        """
    )


def render_landing_page() -> None:
    css = _CSS_PATH.read_text(encoding="utf-8")
    _emit(f"<style>{css}</style><div class='landing-page'></div>")
    _render_header()
    _render_hero()
    _render_value_strip()
    _render_problem()
    _render_how_it_works()
    _render_features()
    _render_scorecard()
    _render_audience()
    _render_final_cta()
    _render_footer()
