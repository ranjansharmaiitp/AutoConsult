"""
AutoConsult — Streamlit Frontend
---------------------------------
A polished, professional UI for the AutoConsult multi-agent system.

Pages / Sections:
  1. Problem Input Form
  2. Live Agent Progress (with step indicators)
  3. Results Viewer (tabbed: Research / Frameworks / ROI / Full Report)
  4. Download Report
"""

import time
import requests
import streamlit as st

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AutoConsult | AI Consulting Engine",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Constants ─────────────────────────────────────────────────────────────────
API_BASE = "http://localhost:8000"

AGENT_STEPS = [
    ("research",   "🔍", "Research Agent",   "Gathers industry data, trends, and benchmarks"),
    ("framework",  "📊", "Framework Agent",  "Applies SWOT, Porter's 5 Forces, strategic options"),
    ("roi",        "💰", "ROI Agent",        "Builds financial model — ROI, NPV, payback period"),
    ("report",     "📝", "Report Agent",     "Synthesises everything into executive report"),
]

INDUSTRIES = [
    "Technology", "Finance & Banking", "Healthcare", "Retail & E-Commerce",
    "Manufacturing", "Consulting & Professional Services", "Energy & Utilities",
    "Education", "Logistics & Supply Chain", "Real Estate", "Other",
]
COMPANY_SIZES = ["Startup (1-50)", "SME (51-500)", "Mid-Market (501-5000)", "Enterprise (5000+)"]
CHALLENGE_TYPES = [
    "Cost Reduction", "Revenue Growth", "Digital Transformation", "Market Expansion",
    "Operational Efficiency", "Talent Management", "Risk Management",
    "Customer Experience", "Supply Chain Optimization", "Mergers & Acquisitions",
]
BUDGET_RANGES = ["< $50K", "$50K - $200K", "$200K - $1M", "$1M - $5M", "$5M+"]


# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
.main { background-color: #0e1117; }
.block-container { padding-top: 2rem; }

/* ── Header ── */
.hero-title {
    font-size: 2.8rem; font-weight: 800;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 0;
}
.hero-subtitle { color: #8b95a1; font-size: 1.1rem; margin-top: 0.2rem; }

/* ── Cards ── */
.metric-card {
    background: #1a1f2e; border-radius: 12px; padding: 1.2rem;
    border: 1px solid #2d3748; text-align: center;
}
.metric-card h3 { color: #667eea; font-size: 1.8rem; margin: 0; }
.metric-card p  { color: #8b95a1; margin: 0; font-size: 0.85rem; }

/* ── Agent step cards ── */
.step-card {
    background: #1a1f2e; border-radius: 10px; padding: 1rem 1.2rem;
    border-left: 4px solid #2d3748; margin-bottom: 0.6rem;
    display: flex; align-items: center; gap: 1rem;
}
.step-card.active  { border-left-color: #667eea; background: #1e2540; }
.step-card.done    { border-left-color: #48bb78; background: #1a2e22; }
.step-card.pending { opacity: 0.45; }

/* ── Report tabs ── */
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] {
    background: #1a1f2e; border-radius: 8px;
    border: 1px solid #2d3748; color: #8b95a1;
    padding: 0.5rem 1.2rem;
}
.stTabs [aria-selected="true"] {
    background: #667eea !important; color: white !important; border-color: #667eea !important;
}
</style>
""", unsafe_allow_html=True)


# ── Session state helpers ─────────────────────────────────────────────────────
def init_state():
    defaults = {
        "job_id": None,
        "analysis_complete": False,
        "report_data": None,
        "current_step": None,
        "steps_completed": [],
        "error": None,
        "show_form": True,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ── API helpers ───────────────────────────────────────────────────────────────
def check_api_health() -> bool:
    try:
        r = requests.get(f"{API_BASE}/health", timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def submit_analysis(payload: dict) -> dict | None:
    try:
        r = requests.post(f"{API_BASE}/api/analyze", json=payload, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Failed to submit analysis: {e}")
        return None


def poll_status(job_id: str) -> dict | None:
    try:
        r = requests.get(f"{API_BASE}/api/status/{job_id}", timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def fetch_report(job_id: str) -> dict | None:
    try:
        r = requests.get(f"{API_BASE}/api/report/{job_id}", timeout=10)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


# ── Sidebar ───────────────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown("## 🧠 AutoConsult")
        st.markdown("*AI-Powered Consulting Engine*")
        st.divider()

        # API health
        healthy = check_api_health()
        status_col = "🟢" if healthy else "🔴"
        st.markdown(f"**API Status:** {status_col} {'Online' if healthy else 'Offline'}")
        if not healthy:
            st.warning("Start the API: `uvicorn backend.main:app --reload`")

        st.divider()
        st.markdown("### How It Works")
        for _, icon, name, desc in AGENT_STEPS:
            st.markdown(f"**{icon} {name}**  \n{desc}")

        st.divider()
        st.markdown("### Powered By")
        st.markdown("- **LangGraph** — Agent orchestration")
        st.markdown("- **LangChain** — LLM framework")
        st.markdown("- **Groq / OpenAI** — Language model")
        st.markdown("- **FastAPI** — Async backend")
        st.markdown("- **Streamlit** — This UI")

        if st.session_state.job_id:
            st.divider()
            st.markdown(f"**Job ID:** `{st.session_state.job_id[:8]}...`")

        st.divider()
        if st.button("🔄 New Analysis", use_container_width=True):
            for key in ["job_id", "analysis_complete", "report_data", "current_step",
                        "steps_completed", "error", "show_form"]:
                st.session_state[key] = None if key not in ["show_form", "steps_completed"] else (True if key == "show_form" else [])
            st.rerun()


# ── Hero header ───────────────────────────────────────────────────────────────
def render_header():
    st.markdown('<p class="hero-title">AutoConsult</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="hero-subtitle">Enterprise-grade AI consulting — Research → Strategy → ROI → Report in minutes</p>',
        unsafe_allow_html=True,
    )
    st.divider()


# ── Input form ────────────────────────────────────────────────────────────────
def render_input_form():
    st.markdown("### 📋 Define Your Business Problem")

    with st.form("analysis_form"):
        problem = st.text_area(
            "Problem Statement *",
            placeholder=(
                "Describe your business challenge in detail. Include context, "
                "current state, and desired outcome.\n\n"
                "Example: Our SaaS company has a 45-day average sales cycle, "
                "double the industry benchmark. We need to identify bottlenecks "
                "and reduce time-to-close by 40% within 6 months."
            ),
            height=160,
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            industry = st.selectbox("Industry *", INDUSTRIES)
            company_size = st.selectbox("Company Size *", COMPANY_SIZES)
        with col2:
            challenge_type = st.selectbox("Challenge Type *", CHALLENGE_TYPES)
            budget_range = st.selectbox("Budget Range *", BUDGET_RANGES)
        with col3:
            timeline = st.text_input("Timeline *", value="6 months", placeholder="e.g. 3 months, 1 year")

        st.markdown("---")
        submitted = st.form_submit_button(
            "🚀 Run AutoConsult Analysis",
            use_container_width=True,
            type="primary",
        )

        if submitted:
            if not problem or len(problem.strip()) < 20:
                st.error("Please provide a detailed problem statement (at least 20 characters).")
                return

            if not check_api_health():
                st.error("Cannot connect to AutoConsult API. Please start the backend first.")
                return

            payload = {
                "problem_statement": problem.strip(),
                "industry": industry,
                "company_size": company_size,
                "challenge_type": challenge_type,
                "budget_range": budget_range,
                "timeline": timeline,
            }

            with st.spinner("Submitting analysis..."):
                result = submit_analysis(payload)

            if result:
                st.session_state.job_id = result["job_id"]
                st.session_state.show_form = False
                st.session_state.steps_completed = []
                st.rerun()


# ── Progress tracker ──────────────────────────────────────────────────────────
def render_progress():
    job_id = st.session_state.job_id
    st.markdown(f"### ⚡ Analysis Running — Job `{job_id[:8]}...`")

    step_placeholder = st.empty()
    status_placeholder = st.empty()

    step_labels = {s[0]: s for s in AGENT_STEPS}
    completed = set()
    active_step = None

    # Polling loop
    while True:
        status = poll_status(job_id)
        if not status:
            time.sleep(2)
            continue

        completed = set(status.get("steps_completed", []))
        active_step = status.get("current_step", "")
        error = status.get("error")
        job_status = status.get("status", "running")

        # Render step cards
        with step_placeholder.container():
            for step_id, icon, name, desc in AGENT_STEPS:
                if step_id in completed:
                    css = "done"
                    badge = "✅"
                elif step_id == active_step:
                    css = "active"
                    badge = "⏳"
                else:
                    css = "pending"
                    badge = "○"

                st.markdown(
                    f'<div class="step-card {css}">'
                    f'<span style="font-size:1.5rem">{icon}</span>'
                    f'<div><strong>{name}</strong> {badge}<br>'
                    f'<small style="color:#8b95a1">{desc}</small></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        # Progress bar
        n_done = len(completed)
        with status_placeholder.container():
            st.progress(n_done / 4, text=f"Step {n_done}/4 complete")

        if error:
            st.error(f"Analysis failed: {error}")
            st.session_state.error = error
            return

        if job_status == "completed":
            st.session_state.steps_completed = list(completed)
            st.session_state.analysis_complete = True
            report = fetch_report(job_id)
            if report:
                st.session_state.report_data = report
            st.rerun()
            return

        if job_status == "failed":
            st.error("Analysis failed. Please try again.")
            return

        time.sleep(3)


# ── Results viewer ────────────────────────────────────────────────────────────
def render_results():
    report = st.session_state.report_data
    if not report:
        st.warning("No report data available.")
        return

    st.markdown("### 🎉 Analysis Complete!")

    # Summary metrics
    mc1, mc2, mc3, mc4 = st.columns(4)
    for col, (label, val) in zip(
        [mc1, mc2, mc3, mc4],
        [("Agents Run", "4"), ("Frameworks", "5+"), ("Time Saved", "~40hrs"), ("Report Ready", "✓")],
    ):
        col.markdown(
            f'<div class="metric-card"><h3>{val}</h3><p>{label}</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # Tabbed output
    tab_report, tab_research, tab_framework, tab_roi = st.tabs(
        ["📄 Full Report", "🔍 Research", "📊 Frameworks", "💰 ROI Analysis"]
    )

    with tab_report:
        final = report.get("final_report", "Report not generated yet.")
        st.markdown(final)
        st.download_button(
            label="⬇️ Download Report (Markdown)",
            data=final,
            file_name="autoconsult_report.md",
            mime="text/markdown",
            use_container_width=True,
            type="primary",
        )

    with tab_research:
        research = report.get("research_data", "No research data available.")
        st.markdown(research)

    with tab_framework:
        framework = report.get("frameworks_analysis", "No framework analysis available.")
        st.markdown(framework)

    with tab_roi:
        roi = report.get("roi_analysis", "No ROI analysis available.")
        st.markdown(roi)


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    init_state()
    render_sidebar()
    render_header()

    if st.session_state.analysis_complete and st.session_state.report_data:
        render_results()
    elif st.session_state.job_id and not st.session_state.show_form:
        render_progress()
    else:
        render_input_form()


if __name__ == "__main__":
    main()
