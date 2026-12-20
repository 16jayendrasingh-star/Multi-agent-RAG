import html
import time

import streamlit as st

from agents import (
    build_reader_agent,
    build_search_agent,
    get_critic_chain,
    get_writer_chain,
)

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* ── Reset & base ── */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #e2e8f0;
}

.stApp {
    background: #0c1017;
    background-image:
        radial-gradient(ellipse 70% 50% at 50% -5%, rgba(13,148,136,0.07) 0%, transparent 70%),
        radial-gradient(ellipse 50% 30% at 50% 105%, rgba(16,185,129,0.04) 0%, transparent 60%);
}

/* ── Hide default streamlit chrome ── */
#MainMenu, footer { visibility: hidden; }
.block-container {
    padding: 2.5rem 1.5rem 4rem;
    max-width: 760px;
}

/* ── Sidebar styling ── */
[data-testid="stSidebar"] {
    background: #0e1219 !important;
    border-right: 1px solid rgba(255,255,255,0.06) !important;
}
[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #f1f5f9 !important;
}

/* ── Top bar ── */
.top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 0 2rem;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 2.5rem;
}
.top-bar-logo {
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.top-bar-icon {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, #0d9488, #10b981);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
}
.top-bar-name {
    font-weight: 700;
    font-size: 1.15rem;
    color: #f1f5f9;
    letter-spacing: -0.02em;
}
.top-bar-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #0d9488;
    background: rgba(13,148,136,0.1);
    border: 1px solid rgba(13,148,136,0.2);
    padding: 0.3rem 0.7rem;
    border-radius: 6px;
    text-transform: uppercase;
}

/* ── Hero section ── */
.hero {
    text-align: center;
    padding: 0 0 2rem;
}
.hero h1 {
    font-family: 'Inter', sans-serif;
    font-size: 2.4rem;
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -0.035em;
    color: #f8fafc;
    margin: 0 0 0.8rem;
}
.hero h1 .accent {
    background: linear-gradient(135deg, #0d9488, #10b981);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-desc {
    font-size: 0.95rem;
    font-weight: 400;
    color: #94a3b8;
    line-height: 1.7;
    max-width: 520px;
    margin: 0 auto;
}

/* ── Divider ── */
.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(13,148,136,0.2), transparent);
    margin: 1.5rem 0 2rem;
}

/* ── Key status banner ── */
.keys-ok {
    background: rgba(16,185,129,0.08);
    border: 1px solid rgba(16,185,129,0.2);
    border-radius: 10px;
    padding: 0.6rem 1rem;
    font-size: 0.8rem;
    color: #10b981;
    text-align: center;
    margin-bottom: 1.5rem;
    font-weight: 500;
}
.keys-missing {
    background: rgba(239,68,68,0.08);
    border: 1px solid rgba(239,68,68,0.2);
    border-radius: 10px;
    padding: 0.6rem 1rem;
    font-size: 0.8rem;
    color: #ef4444;
    text-align: center;
    margin-bottom: 1.5rem;
    font-weight: 500;
}

/* ── Streamlit input overrides ── */
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #f1f5f9 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.95rem !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: #0d9488 !important;
    box-shadow: 0 0 0 3px rgba(13,148,136,0.12) !important;
}
.stTextInput > div > div > input::placeholder {
    color: #475569 !important;
}
.stTextInput > label {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.68rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    color: #64748b !important;
    font-weight: 600 !important;
}

/* ── Button ── */
.stButton > button {
    background: linear-gradient(135deg, #0d9488 0%, #10b981 100%) !important;
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    letter-spacing: 0.01em !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.72rem 1.8rem !important;
    cursor: pointer !important;
    transition: transform 0.15s, box-shadow 0.15s, opacity 0.15s !important;
    box-shadow: 0 4px 16px rgba(13,148,136,0.25) !important;
    width: 100%;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 24px rgba(13,148,136,0.35) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ── Pipeline section ── */
.pipeline-heading {
    font-family: 'Inter', sans-serif;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #64748b;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.pipeline-heading::after {
    content: '';
    flex: 1;
    height: 1px;
    background: rgba(255,255,255,0.06);
}

/* ── Step cards ── */
.step-card {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 1rem 1.4rem;
    margin-bottom: 0.6rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s, background 0.3s;
    display: flex;
    align-items: center;
    gap: 1rem;
}
.step-card.active {
    border-color: rgba(13,148,136,0.4);
    background: rgba(13,148,136,0.04);
}
.step-card.done {
    border-color: rgba(16,185,129,0.3);
    background: rgba(16,185,129,0.03);
}
.step-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: rgba(255,255,255,0.04);
    transition: background 0.3s;
}
.step-card.active::before { background: #0d9488; }
.step-card.done::before   { background: #10b981; }

.step-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    font-weight: 600;
    color: #475569;
    background: rgba(255,255,255,0.04);
    padding: 0.3rem 0.55rem;
    border-radius: 6px;
    min-width: 32px;
    text-align: center;
    flex-shrink: 0;
}
.step-card.active .step-num { color: #0d9488; background: rgba(13,148,136,0.1); }
.step-card.done .step-num   { color: #10b981; background: rgba(16,185,129,0.1); }

.step-info {
    flex: 1;
    min-width: 0;
}
.step-title {
    font-family: 'Inter', sans-serif;
    font-size: 0.88rem;
    font-weight: 600;
    color: #e2e8f0;
    margin-bottom: 0.15rem;
}
.step-desc {
    font-size: 0.76rem;
    color: #64748b;
    font-weight: 400;
}

.step-status {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    flex-shrink: 0;
}
.status-waiting  { color: #334155; }
.status-running  { color: #0d9488; }
.status-done     { color: #10b981; }

/* ── Results section ── */
.results-heading {
    font-family: 'Inter', sans-serif;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #64748b;
    margin: 2.5rem 0 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.results-heading::after {
    content: '';
    flex: 1;
    height: 1px;
    background: rgba(255,255,255,0.06);
}

/* ── Result panels ── */
.result-panel {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    margin-top: 0.6rem;
    margin-bottom: 1rem;
}
.result-panel-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #64748b;
    margin-bottom: 0.8rem;
    padding-bottom: 0.6rem;
    border-bottom: 1px solid rgba(255,255,255,0.05);
}
.result-content {
    font-size: 0.88rem;
    line-height: 1.75;
    color: #cbd5e1;
    white-space: pre-wrap;
    font-family: 'Inter', sans-serif;
}

/* ── Report panel ── */
.report-panel {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(13,148,136,0.2);
    border-radius: 14px;
    padding: 2rem 2rem;
    margin-top: 0.6rem;
}
.feedback-panel {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(16,185,129,0.2);
    border-radius: 14px;
    padding: 2rem 2rem;
    margin-top: 0.6rem;
}
.panel-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 1rem;
    padding-bottom: 0.6rem;
}
.panel-label.teal {
    color: #0d9488;
    border-bottom: 1px solid rgba(13,148,136,0.15);
}
.panel-label.green {
    color: #10b981;
    border-bottom: 1px solid rgba(16,185,129,0.15);
}

/* ── Spinner ── */
.stSpinner > div { color: #0d9488 !important; }

/* ── Expander overrides ── */
details summary {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.72rem !important;
    color: #64748b !important;
    letter-spacing: 0.06em !important;
    cursor: pointer;
}

/* ── Download button ── */
.stDownloadButton > button {
    background: rgba(255,255,255,0.04) !important;
    color: #94a3b8 !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.82rem !important;
    transition: all 0.2s !important;
}
.stDownloadButton > button:hover {
    background: rgba(13,148,136,0.1) !important;
    border-color: rgba(13,148,136,0.3) !important;
    color: #0d9488 !important;
}

/* ── Footer ── */
.footer-note {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: #334155;
    text-align: center;
    margin-top: 3.5rem;
    letter-spacing: 0.05em;
    padding-top: 1.5rem;
    border-top: 1px solid rgba(255,255,255,0.04);
}
</style>
""", unsafe_allow_html=True)


# ── Sidebar: API Key inputs ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔑 API Keys")
    st.markdown(
        "<p style='font-size:0.8rem;color:#94a3b8;margin-bottom:1rem;'>"
        "Your keys are never stored. They stay in your browser session only.</p>",
        unsafe_allow_html=True,
    )

    groq_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="Get your free key at [console.groq.com/keys](https://console.groq.com/keys)",
    )
    tavily_key = st.text_input(
        "Tavily API Key",
        type="password",
        placeholder="tvly-...",
        help="Get your free key at [app.tavily.com](https://app.tavily.com)",
    )

    st.markdown("---")
    st.markdown(
        "<p style='font-size:0.72rem;color:#475569;'>"
        "🔒 Keys are used only for this session and are not saved anywhere.</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:0.72rem;color:#475569;'>"
        "📖 <b>How to get keys:</b></p>"
        "<ul style='font-size:0.72rem;color:#475569;margin-top:0.2rem;'>"
        "<li><a href='https://console.groq.com/keys' target='_blank'>Groq</a> — Free tier, instant signup</li>"
        "<li><a href='https://app.tavily.com' target='_blank'>Tavily</a> — Free tier, 1000 searches/month</li>"
        "</ul>",
        unsafe_allow_html=True,
    )

keys_ready = bool(groq_key and tavily_key)


# ── Helper: render a step card ────────────────────────────────────────────────
def step_card(num: str, title: str, state: str, desc: str = ""):
    status_map = {
        "waiting": ("QUEUED",    "status-waiting"),
        "running": ("● RUNNING", "status-running"),
        "done":    ("✓ DONE",    "status-done"),
    }
    label, cls = status_map.get(state, ("", ""))
    card_cls = {"running": "active", "done": "done"}.get(state, "")
    st.markdown(f"""
    <div class="step-card {card_cls}">
        <span class="step-num">{num}</span>
        <div class="step-info">
            <div class="step-title">{title}</div>
            <div class="step-desc">{desc}</div>
        </div>
        <span class="step-status {cls}">{label}</span>
    </div>
    """, unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
for key in ("results", "running", "done"):
    if key not in st.session_state:
        st.session_state[key] = {} if key == "results" else False


# ── Top bar ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="top-bar">
    <div class="top-bar-logo">
        <div class="top-bar-icon">🔬</div>
        <span class="top-bar-name">ResearchMind</span>
    </div>
    <span class="top-bar-badge">Multi-Agent System</span>
</div>
""", unsafe_allow_html=True)


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>AI-Powered<br><span class="accent">Research Agent</span></h1>
    <p class="hero-desc">
        Four specialized AI agents collaborate to search, analyze, write,
        and critique — delivering polished research reports on any topic.
    </p>
</div>
""", unsafe_allow_html=True)


# ── Key status banner ────────────────────────────────────────────────────────
if keys_ready:
    st.markdown('<div class="keys-ok">✓ API keys configured — ready to go</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="keys-missing">⚠ Enter your API keys in the sidebar to get started</div>', unsafe_allow_html=True)


# ── Input section ─────────────────────────────────────────────────────────────
topic = st.text_input(
    "Research Topic",
    placeholder="e.g. Quantum computing breakthroughs in 2025",
    key="topic_input",
    label_visibility="visible",
)
run_btn = st.button("▶  Start Research Pipeline", use_container_width=True, disabled=not keys_ready)

st.markdown('<div class="divider"></div>', unsafe_allow_html=True)


# ── Pipeline tracker ──────────────────────────────────────────────────────────
st.markdown('<div class="pipeline-heading">Pipeline Status</div>', unsafe_allow_html=True)

r = st.session_state.results
done = st.session_state.done

def s(step):
    if not r:
        return "waiting"
    steps = ["search", "reader", "writer", "critic"]
    if step in r:
        return "done"
    if st.session_state.running:
        for i, k in enumerate(steps):
            if k not in r:
                return "running" if k == step else "waiting"
    return "waiting"

step_card("01", "Search Agent",  s("search"),  "Discovers recent web sources & information")
step_card("02", "Reader Agent",  s("reader"),  "Scrapes & extracts content from top results")
step_card("03", "Writer Chain",  s("writer"),  "Synthesizes findings into a structured report")
step_card("04", "Critic Chain",  s("critic"),  "Reviews quality & scores the final report")


# ── Run pipeline ──────────────────────────────────────────────────────────────
if run_btn:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.rerun()

if st.session_state.running and not st.session_state.done and keys_ready:
    results = {}
    topic_val = st.session_state.topic_input

    try:
        # ── Step 1: Search ──
        with st.spinner("🔍  Search Agent is working…"):
            search_agent = build_search_agent(groq_key, tavily_key)
            sr = search_agent.invoke({
                "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
            })
            results["search"] = sr["messages"][-1].content
            st.session_state.results = dict(results)

        # ── Step 2: Reader ──
        with st.spinner("📄  Reader Agent is analyzing sources…"):
            reader_agent = build_reader_agent(groq_key)
            rr = reader_agent.invoke({
                "messages": [(
                    "user",
                    (
                        f"Based on the following search results about '{topic_val}', "
                        "pick the most relevant URL and scrape it for deeper content.\n\n"
                        f"Search Results:\n{results['search'][:800]}"
                    ),
                )]
            })
            results["reader"] = rr["messages"][-1].content
            st.session_state.results = dict(results)

        # ── Step 3: Writer ──
        with st.spinner("✍️  Writer is drafting the report…"):
            writer_chain = get_writer_chain(groq_key)
            research_combined = (
                f"SEARCH RESULTS:\n{results['search']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
            )
            results["writer"] = writer_chain.invoke({
                "topic": topic_val,
                "research": research_combined
            })
            st.session_state.results = dict(results)

        # ── Step 4: Critic ──
        with st.spinner("🧐  Critic is reviewing the report…"):
            critic_chain = get_critic_chain(groq_key)
            results["critic"] = critic_chain.invoke({
                "report": results["writer"]
            })
            st.session_state.results = dict(results)

        st.session_state.done = True
    except Exception as exc:  # noqa: BLE001
        st.error(f"Pipeline execution failed: {exc}")
    finally:
        st.session_state.running = False

    if st.session_state.done:
        st.rerun()


# ── Results display ───────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="results-heading">Results</div>', unsafe_allow_html=True)

    # Raw outputs in expanders (escape raw web/LLM text before HTML rendering)
    if "search" in r:
        with st.expander("🔍 Search Results", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Search Agent Output</div>'
                        f'<div class="result-content">{html.escape(r["search"])}</div></div>', unsafe_allow_html=True)

    if "reader" in r:
        with st.expander("📄 Extracted Content", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Reader Agent Output</div>'
                        f'<div class="result-content">{html.escape(r["reader"])}</div></div>', unsafe_allow_html=True)

    # Final report
    if "writer" in r:
        st.markdown("""
        <div class="report-panel">
            <div class="panel-label teal">📝 Research Report</div>
        """, unsafe_allow_html=True)
        st.markdown(r["writer"])   # render markdown natively
        st.markdown("</div>", unsafe_allow_html=True)

        # Download
        st.download_button(
            label="⬇  Download Report (.md)",
            data=r["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
        )

    # Critic feedback
    if "critic" in r:
        st.markdown("""
        <div class="feedback-panel">
            <div class="panel-label green">🧐 Quality Review</div>
        """, unsafe_allow_html=True)
        st.markdown(r["critic"])
        st.markdown("</div>", unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer-note">
    ResearchMind · Powered by LangChain & LangGraph · Built with Streamlit
</div>
""", unsafe_allow_html=True)