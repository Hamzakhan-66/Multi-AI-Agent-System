import streamlit as st
import time
from pipeline import run_research_pipeline

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Research System",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Space+Mono:wght@400;700&display=swap');

  /* ── Global reset ── */
  html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: #0a0a0f;
    color: #e8e6f0;
  }

  .stApp { background-color: #0a0a0f; }

  /* ── Hide Streamlit chrome ── */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding: 2rem 3rem 4rem 3rem; max-width: 1100px; }

  /* ── Hero header ── */
  .hero {
    text-align: center;
    padding: 3.5rem 0 2rem 0;
    position: relative;
  }
  .hero::before {
    content: "";
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse 70% 50% at 50% 0%, rgba(139,92,246,0.18) 0%, transparent 70%);
    pointer-events: none;
  }
  .hero-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.28em;
    text-transform: uppercase;
    color: #7c6af5;
    margin-bottom: 0.9rem;
  }
  .hero-title {
    font-size: clamp(2.2rem, 5vw, 3.6rem);
    font-weight: 800;
    line-height: 1.05;
    background: linear-gradient(135deg, #c4b5fd 0%, #818cf8 45%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 1rem 0;
  }
  .hero-sub {
    font-size: 1rem;
    color: #8b8ba0;
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.65;
  }

  /* ── Input box ── */
  .stTextInput > div > div > input {
    background: #13131f !important;
    border: 1.5px solid #2a2a40 !important;
    border-radius: 10px !important;
    color: #e8e6f0 !important;
    font-family: 'Syne', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.85rem 1.1rem !important;
    transition: border-color 0.2s;
  }
  .stTextInput > div > div > input:focus {
    border-color: #7c6af5 !important;
    box-shadow: 0 0 0 3px rgba(124,106,245,0.15) !important;
  }
  .stTextInput > div > div > input::placeholder { color: #4a4a65 !important; }
  label[data-testid="stWidgetLabel"] {
    font-size: 0.78rem !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    color: #7c6af5 !important;
    font-family: 'Space Mono', monospace !important;
  }

  /* ── Button ── */
  .stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #7c6af5 0%, #6366f1 100%) !important;
    color: #fff !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.06em !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.8rem 1.5rem !important;
    cursor: pointer !important;
    transition: opacity 0.2s, transform 0.15s !important;
  }
  .stButton > button:hover {
    opacity: 0.88 !important;
    transform: translateY(-1px) !important;
  }
  .stButton > button:active { transform: translateY(0) !important; }
  .stButton > button:disabled {
    opacity: 0.4 !important;
    cursor: not-allowed !important;
  }

  /* ── Pipeline step cards ── */
  .pipeline-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.75rem;
    margin: 2rem 0;
  }
  @media (max-width: 750px) { .pipeline-grid { grid-template-columns: repeat(2,1fr); } }

  .step-card {
    background: #13131f;
    border: 1.5px solid #1e1e30;
    border-radius: 12px;
    padding: 1.1rem 1rem;
    text-align: center;
    transition: border-color 0.3s, box-shadow 0.3s;
  }
  .step-card.active {
    border-color: #7c6af5;
    box-shadow: 0 0 20px rgba(124,106,245,0.2);
    background: #16152a;
  }
  .step-card.done {
    border-color: #34d399;
    box-shadow: 0 0 14px rgba(52,211,153,0.12);
    background: #0f1f19;
  }
  .step-icon { font-size: 1.6rem; margin-bottom: 0.4rem; }
  .step-name {
    font-size: 0.72rem;
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #6b6b85;
  }
  .step-card.active .step-name { color: #a78bfa; }
  .step-card.done .step-name  { color: #6ee7b7; }

  /* ── Result panels ── */
  .result-panel {
    background: #13131f;
    border: 1.5px solid #1e1e30;
    border-radius: 14px;
    padding: 1.5rem 1.6rem;
    margin-bottom: 1.2rem;
    animation: fadeUp 0.45s ease both;
  }
  @keyframes fadeUp {
    from { opacity:0; transform:translateY(14px); }
    to   { opacity:1; transform:translateY(0); }
  }
  .panel-header {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin-bottom: 1rem;
  }
  .panel-badge {
    font-family: 'Space Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    font-weight: 700;
  }
  .badge-search  { background: rgba(56,189,248,0.12); color: #38bdf8; border: 1px solid rgba(56,189,248,0.3); }
  .badge-reader  { background: rgba(167,139,250,0.12); color: #a78bfa; border: 1px solid rgba(167,139,250,0.3); }
  .badge-report  { background: rgba(251,191,36,0.10); color: #fbbf24; border: 1px solid rgba(251,191,36,0.25); }
  .badge-critic  { background: rgba(52,211,153,0.10); color: #34d399; border: 1px solid rgba(52,211,153,0.25); }
  .panel-title {
    font-size: 1rem;
    font-weight: 700;
    color: #d4d0e8;
  }
  .panel-content {
    font-size: 0.92rem;
    line-height: 1.75;
    color: #9d9bb5;
    white-space: pre-wrap;
    word-break: break-word;
    font-family: 'Space Mono', monospace;
    max-height: 380px;
    overflow-y: auto;
    padding-right: 0.3rem;
  }
  .panel-content::-webkit-scrollbar { width: 4px; }
  .panel-content::-webkit-scrollbar-track { background: #0a0a0f; }
  .panel-content::-webkit-scrollbar-thumb { background: #2a2a40; border-radius: 4px; }

  /* ── Progress bar override ── */
  .stProgress > div > div > div { background: linear-gradient(90deg,#7c6af5,#38bdf8) !important; }

  /* ── Status / spinner ── */
  .status-line {
    font-family: 'Space Mono', monospace;
    font-size: 0.78rem;
    letter-spacing: 0.08em;
    color: #7c6af5;
    margin: 0.3rem 0;
    padding: 0.5rem 0.8rem;
    background: rgba(124,106,245,0.07);
    border-left: 3px solid #7c6af5;
    border-radius: 0 6px 6px 0;
  }

  /* ── Divider ── */
  hr { border-color: #1e1e30 !important; margin: 2rem 0 !important; }

  /* ── Error ── */
  .stAlert { border-radius: 10px !important; }

  /* ── Tabs ── */
  .stTabs [data-baseweb="tab-list"] {
    background: #13131f;
    border-radius: 10px;
    padding: 0.3rem;
    gap: 0.2rem;
    border: 1.5px solid #1e1e30;
  }
  .stTabs [data-baseweb="tab"] {
    font-family: 'Syne', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.06em !important;
    color: #6b6b85 !important;
    border-radius: 7px !important;
    padding: 0.45rem 1rem !important;
  }
  .stTabs [aria-selected="true"] {
    background: rgba(124,106,245,0.15) !important;
    color: #a78bfa !important;
  }
</style>
""", unsafe_allow_html=True)


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-label">Multi-Agent Research System</div>
  <h1 class="hero-title">Deep Research,<br>Fully Automated</h1>
  <p class="hero-sub">
    Four specialized AI agents — Search, Reader, Writer, Critic —
    collaborate in sequence to produce a researched, reviewed report on any topic.
  </p>
</div>
""", unsafe_allow_html=True)

# ── Pipeline visual (static labels) ──────────────────────────────────────────
STEPS = [
    ("🔍", "Search Agent"),
    ("📖", "Reader Agent"),
    ("✍️", "Writer Chain"),
    ("🧐", "Critic Chain"),
]


def render_pipeline_steps(active: int = -1, done_up_to: int = -1):
    cols = st.columns(4)
    for i, (icon, name) in enumerate(STEPS):
        cls = "step-card"
        if i == active:
            cls += " active"
        elif i <= done_up_to:
            cls += " done"
        with cols[i]:
            st.markdown(f"""
            <div class="{cls}">
              <div class="step-icon">{icon if i > done_up_to else '✅'}</div>
              <div class="step-name">{name}</div>
            </div>""", unsafe_allow_html=True)


# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
col_input, col_btn = st.columns([4, 1])
with col_input:
    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Quantum computing breakthroughs in 2025",
        label_visibility="visible",
    )
with col_btn:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    run = st.button("Run Pipeline", disabled=not bool(topic and topic.strip()))

# ── Session state ─────────────────────────────────────────────────────────────
if "results" not in st.session_state:
    st.session_state.results = None
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""

# ── Run pipeline ──────────────────────────────────────────────────────────────
if run and topic.strip():
    st.session_state.results = None
    st.session_state.last_topic = topic.strip()

    progress_bar = st.progress(0)
    status_placeholder = st.empty()
    steps_placeholder = st.empty()

    step_labels = [
        ("🔍 Search Agent", "Searching the web for reliable sources…"),
        ("📖 Reader Agent", "Reading and scraping page content…"),
        ("✍️ Writer Chain", "Composing the research report…"),
        ("🧐 Critic Chain", "Reviewing and critiquing the report…"),
    ]

    # We monkey-patch run_research_pipeline to stream step updates into the UI
    # by running it in a controlled way with live placeholders.

    partial = {}

    try:
        from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

        # ── Step 1: Search ──
        with steps_placeholder.container():
            render_pipeline_steps(active=0, done_up_to=-1)
        status_placeholder.markdown('<div class="status-line">🔍 Search Agent is searching the web…</div>', unsafe_allow_html=True)
        progress_bar.progress(5)

        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic.strip()}")]
        })
        partial["search_results"] = search_result['messages'][-1].content
        progress_bar.progress(25)

        # ── Step 2: Reader ──
        with steps_placeholder.container():
            render_pipeline_steps(active=1, done_up_to=0)
        status_placeholder.markdown('<div class="status-line">📖 Reader Agent is scraping and summarising content…</div>', unsafe_allow_html=True)

        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [(
                "user",
                f"Read and summarize recent, reliable and detailed information about: {topic.strip()}\n"
                f"Search Results:\n{partial['search_results'][:800]}"
            )]
        })
        partial["scraped_content"] = reader_result['messages'][-1].content
        progress_bar.progress(50)

        # ── Step 3: Writer ──
        with steps_placeholder.container():
            render_pipeline_steps(active=2, done_up_to=1)
        status_placeholder.markdown('<div class="status-line">✍️ Writer Chain is drafting the report…</div>', unsafe_allow_html=True)

        research_combined = (
            f"SEARCH RESULTS:\n{partial['search_results']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{partial['scraped_content']}"
        )
        partial["report"] = writer_chain.invoke({
            "topic": topic.strip(),
            "research": research_combined
        })
        progress_bar.progress(75)

        # ── Step 4: Critic ──
        with steps_placeholder.container():
            render_pipeline_steps(active=3, done_up_to=2)
        status_placeholder.markdown('<div class="status-line">🧐 Critic Chain is reviewing the report…</div>', unsafe_allow_html=True)

        partial["feedback"] = critic_chain.invoke({
            "report": partial["report"]
        })
        progress_bar.progress(100)

        # ── Done ──
        with steps_placeholder.container():
            render_pipeline_steps(active=-1, done_up_to=3)
        status_placeholder.markdown('<div class="status-line">✅ Pipeline complete!</div>', unsafe_allow_html=True)
        time.sleep(0.6)
        status_placeholder.empty()

        st.session_state.results = partial

    except Exception as e:
        status_placeholder.empty()
        steps_placeholder.empty()
        progress_bar.empty()
        st.error(f"**Pipeline error:** {e}")

# ── Idle state ────────────────────────────────────────────────────────────────
elif not st.session_state.results:
    render_pipeline_steps()

# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.results:
    res = st.session_state.results
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="margin-bottom:1.5rem">
      <span style="font-family:'Space Mono',monospace;font-size:0.7rem;letter-spacing:0.2em;
                   text-transform:uppercase;color:#7c6af5;">Results for</span><br>
      <span style="font-size:1.55rem;font-weight:800;color:#e8e6f0;">
        {st.session_state.last_topic}
      </span>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["📄 Full Report", "🧐 Critique", "🔍 Search Data", "📖 Scraped Content"])

    with tab1:
        st.markdown(f"""
        <div class="result-panel">
          <div class="panel-header">
            <span class="panel-badge badge-report">Final Report</span>
            <span class="panel-title">Research Report</span>
          </div>
          <div class="panel-content">{res.get("report","—")}</div>
        </div>
        """, unsafe_allow_html=True)

        # Download button
        st.download_button(
            label="⬇ Download Report (.txt)",
            data=str(res.get("report", "")),
            file_name=f"report_{st.session_state.last_topic[:40].replace(' ','_')}.txt",
            mime="text/plain",
        )

    with tab2:
        st.markdown(f"""
        <div class="result-panel">
          <div class="panel-header">
            <span class="panel-badge badge-critic">Critic Chain</span>
            <span class="panel-title">Expert Critique & Feedback</span>
          </div>
          <div class="panel-content">{res.get("feedback","—")}</div>
        </div>
        """, unsafe_allow_html=True)

    with tab3:
        st.markdown(f"""
        <div class="result-panel">
          <div class="panel-header">
            <span class="panel-badge badge-search">Search Agent</span>
            <span class="panel-title">Raw Search Results</span>
          </div>
          <div class="panel-content">{res.get("search_results","—")}</div>
        </div>
        """, unsafe_allow_html=True)

    with tab4:
        st.markdown(f"""
        <div class="result-panel">
          <div class="panel-header">
            <span class="panel-badge badge-reader">Reader Agent</span>
            <span class="panel-title">Scraped & Summarised Content</span>
          </div>
          <div class="panel-content">{res.get("scraped_content","—")}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── New search button ──
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄 Run Another Research"):
        st.session_state.results = None
        st.session_state.last_topic = ""
        st.rerun()