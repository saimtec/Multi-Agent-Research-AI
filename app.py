from __future__ import annotations

import html
import json
import re
from typing import Any

import streamlit as st

from main import execute_research_workflow
from model_router import ProviderPreference, get_provider_status

st.set_page_config(
    page_title="SaimTec Research AI | Multi-Agent Intelligence",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

_CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: radial-gradient(circle at 12% 8%, rgba(56, 189, 248, 0.08), transparent 36%),
                radial-gradient(circle at 88% 12%, rgba(129, 140, 248, 0.09), transparent 38%),
                #080C14;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] {
    background: rgba(8, 12, 20, 0.72);
    backdrop-filter: blur(10px);
}

.hero-shell {
    background: linear-gradient(135deg, rgba(16, 23, 38, 0.94), rgba(15, 23, 42, 0.88));
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 18px;
    padding: 1.75rem 2rem;
    margin-bottom: 1.35rem;
    box-shadow: 0 20px 45px -24px rgba(0, 0, 0, 0.8);
}

.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #38BDF8;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 999px;
    padding: 0.28rem 0.75rem;
    margin-bottom: 0.85rem;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.15rem;
    font-weight: 700;
    line-height: 1.15;
    margin: 0 0 0.5rem 0;
    background: linear-gradient(95deg, #F8FAFC 10%, #38BDF8 55%, #A5B4FC 95%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-sub {
    color: #94A3B8;
    font-size: 0.98rem;
    line-height: 1.55;
    margin: 0;
    max-width: 780px;
}

.pill-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 1rem;
}

.tech-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #CBD5E1;
    background: rgba(30, 41, 59, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 8px;
    padding: 0.28rem 0.65rem;
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.9rem;
    margin: 1rem 0 1.25rem 0;
}

@media (max-width: 900px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

.kpi-card {
    background: rgba(16, 23, 38, 0.88);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 1rem 1.15rem;
    transition: border-color 0.2s ease;
}

.kpi-card:hover {
    border-color: rgba(56, 189, 248, 0.4);
}

.kpi-label {
    font-size: 0.74rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8;
    margin-bottom: 0.35rem;
}

.kpi-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.55rem;
    font-weight: 700;
    color: #F8FAFC;
}

.kpi-note {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    color: #38BDF8;
    margin-top: 0.25rem;
}

.brief-surface {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 16px;
    padding: 1.5rem 1.75rem;
    margin-top: 0.5rem;
}

.source-card {
    background: rgba(16, 23, 38, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.85rem;
}

.source-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.75rem;
    flex-wrap: wrap;
    margin-bottom: 0.45rem;
}

.source-domain {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    color: #38BDF8;
}

.badge-ok {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #34D399;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.32);
    border-radius: 999px;
    padding: 0.16rem 0.55rem;
}

.badge-muted {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #94A3B8;
    background: rgba(148, 163, 184, 0.12);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 999px;
    padding: 0.16rem 0.55rem;
}

.source-title {
    font-weight: 600;
    font-size: 0.98rem;
    color: #F1F5F9;
    text-decoration: none;
}

.source-title:hover {
    color: #38BDF8;
    text-decoration: underline;
}

.source-snippet {
    color: #94A3B8;
    font-size: 0.88rem;
    line-height: 1.5;
    margin-top: 0.4rem;
}

.stage-row {
    background: rgba(16, 23, 38, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 12px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.6rem;
}

.stage-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.75rem;
    flex-wrap: wrap;
}

.stage-name {
    font-weight: 600;
    color: #F8FAFC;
    font-size: 0.92rem;
}

.stage-meta {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: #38BDF8;
}

.bar-track {
    width: 100%;
    height: 6px;
    background: rgba(148, 163, 184, 0.14);
    border-radius: 999px;
    margin: 0.5rem 0 0.35rem 0;
    overflow: hidden;
}

.bar-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #38BDF8, #818CF8);
}

.sidebar-card {
    background: rgba(16, 23, 38, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 12px;
    padding: 0.75rem 0.9rem;
    margin-bottom: 0.75rem;
}

.status-dot-ok { color: #34D399; font-weight: 600; }
.status-dot-off { color: #F87171; font-weight: 600; }

.stTabs [data-baseweb="tab-list"] {
    gap: 0.4rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.16);
}

.stTabs [data-baseweb="tab"] {
    background: rgba(16, 23, 38, 0.55);
    border-radius: 10px 10px 0 0;
    padding: 0.55rem 1rem;
    color: #94A3B8;
}

.stTabs [aria-selected="true"] {
    background: rgba(56, 189, 248, 0.14) !important;
    color: #38BDF8 !important;
    border-bottom: 2px solid #38BDF8 !important;
}
</style>
"""

st.markdown(_CUSTOM_CSS, unsafe_allow_html=True)

_DEMO_TOPICS = [
    "Model Context Protocol (MCP) enterprise adoption & security",
    "Groq LPU vs GPU inference economics in 2026",
    "Agentic RAG vs GraphRAG architectural tradeoffs",
]


def _init_session_state() -> None:
    if "history" not in st.session_state:
        st.session_state.history = []
    if "active_result" not in st.session_state:
        st.session_state.active_result = None
    if "topic_input" not in st.session_state:
        st.session_state.topic_input = ""


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return slug[:48] or "research-briefing"


def _render_sidebar() -> dict[str, Any]:
    with st.sidebar:
        st.markdown("### 🛰️ SaimTec Research")
        st.caption("Autonomous Multi-Agent Intelligence")

        status = get_provider_status()
        gemini_badge = '<span class="status-dot-ok">● Ready</span>' if status["gemini"] else '<span class="status-dot-off">● Missing</span>'
        groq_badge = '<span class="status-dot-ok">● Ready</span>' if status["groq"] else '<span class="status-dot-off">● Missing</span>'
        tavily_badge = '<span class="status-dot-ok">● Ready</span>' if status["tavily"] else '<span class="status-dot-off">● Missing</span>'

        st.markdown(
            f"""
            <div class="sidebar-card">
                <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.06em;color:#94A3B8;margin-bottom:0.45rem;">Provider Health</div>
                <div style="display:flex;justify-content:space-between;font-size:0.86rem;margin-bottom:0.25rem;"><span>Google Gemini</span>{gemini_badge}</div>
                <div style="display:flex;justify-content:space-between;font-size:0.86rem;margin-bottom:0.25rem;"><span>Groq LPU</span>{groq_badge}</div>
                <div style="display:flex;justify-content:space-between;font-size:0.86rem;"><span>Tavily Search</span>{tavily_badge}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("#### Routing & Token Controls")
        route_choice = st.selectbox(
            "LLM Routing Mode",
            options=["hybrid", "gemini", "groq"],
            format_func=lambda v: {
                "hybrid": "Hybrid Auto-Failover (Recommended)",
                "gemini": "Gemini Primary (+ Groq Backup)",
                "groq": "Groq Primary (+ Gemini Backup)",
            }[v],
        )
        max_results = st.slider("Tavily Sources", min_value=3, max_value=6, value=4)
        max_scrape_pages = st.slider("Concurrent Deep Scrapes", min_value=1, max_value=3, value=2)

        st.markdown("#### Self-Critique Gate")
        auto_revise = st.toggle("Enable Auto-Revision Loop", value=True)
        revision_threshold = st.slider(
            "Revise When Score <",
            min_value=6,
            max_value=9,
            value=8,
            disabled=not auto_revise,
        )

        if st.session_state.history:
            st.markdown("#### Session Archive")
            for idx, item in enumerate(reversed(st.session_state.history[-6:])):
                score = item.get("final_score")
                tag = f"{score}/10" if score is not None else "Done"
                label = f"{tag} · {item['subject'][:34]}"
                if st.button(label, key=f"hist_{idx}", width="stretch"):
                    st.session_state.active_result = item
                    st.rerun()

    return {
        "preference": route_choice,
        "max_results": max_results,
        "max_scrape_pages": max_scrape_pages,
        "auto_revise": auto_revise,
        "revision_threshold": revision_threshold,
        "provider_status": status,
    }


def _render_hero() -> None:
    st.markdown(
        """
        <div class="hero-shell">
            <div class="hero-eyebrow">Multi-Agent Research Workstation · Gemini + Groq Failover</div>
            <h1 class="hero-title">SaimTec Research AI</h1>
            <p class="hero-sub">
                Token-frugal autonomous research pipeline combining direct Tavily discovery, concurrent async web
                extraction, dual-provider LLM routing, and an automated critique-and-revision quality gate.
            </p>
            <div class="pill-row">
                <span class="tech-pill">Tavily Direct Discovery</span>
                <span class="tech-pill">aiohttp Concurrent Scraping</span>
                <span class="tech-pill">Groq Fast Inference</span>
                <span class="tech-pill">Gemini Synthesis</span>
                <span class="tech-pill">Self-Critique Revision Gate</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_kpis(result: dict[str, Any]) -> None:
    initial_score = result.get("initial_score")
    final_score = result.get("final_score")
    if final_score is not None and result.get("revised") and initial_score is not None:
        score_val = f"{final_score}/10"
        score_note = f"Auto-revised from {initial_score}/10"
    elif final_score is not None:
        score_val = f"{final_score}/10"
        score_note = "Passed first-pass gate"
    else:
        score_val = "N/A"
        score_note = "Score unavailable"

    sources = result.get("sources", [])
    scraped_ok = sum(1 for s in sources if s.get("scrape_status") == "scraped")
    total_chars = sum(s.get("char_count", 0) for s in sources)

    providers = sorted({m.split(":", 1)[0].upper() for m in result.get("models_used", {}).values()})
    provider_text = " + ".join(providers) if providers else "N/A"

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Editorial Quality</div>
                <div class="kpi-value">{html.escape(score_val)}</div>
                <div class="kpi-note">{html.escape(score_note)}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Sources Grounded</div>
                <div class="kpi-value">{scraped_ok}/{len(sources)}</div>
                <div class="kpi-note">{total_chars:,} cleaned chars scraped</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">End-to-End Latency</div>
                <div class="kpi-value">{result.get('total_duration_s', 0)}s</div>
                <div class="kpi-note">{len(result.get('stages', []))} pipeline stages</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Active Providers</div>
                <div class="kpi-value" style="font-size:1.28rem;padding-top:0.2rem;">{html.escape(provider_text)}</div>
                <div class="kpi-note">{len(result.get('models_used', {}))} LLM calls total</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_result_tabs(result: dict[str, Any]) -> None:
    tab_brief, tab_sources, tab_critique, tab_telemetry = st.tabs([
        "📄 Executive Briefing",
        "🌐 Source Intelligence",
        "🧪 Editorial Critique",
        "⚡ Pipeline Telemetry",
    ])

    with tab_brief:
        col_dl1, col_dl2, _ = st.columns([1.2, 1.2, 3.6])
        slug = _slugify(result["subject"])
        with col_dl1:
            st.download_button(
                "Download Markdown",
                data=result["briefing"],
                file_name=f"{slug}.md",
                mime="text/markdown",
                width="stretch",
            )
        with col_dl2:
            st.download_button(
                "Export Run JSON",
                data=json.dumps(result, indent=2),
                file_name=f"{slug}.json",
                mime="application/json",
                width="stretch",
            )

        st.markdown('<div class="brief-surface">', unsafe_allow_html=True)
        st.markdown(result["briefing"])
        st.markdown("</div>", unsafe_allow_html=True)

        if result.get("revised"):
            with st.expander("Compare Initial Draft vs. Auto-Revised Final"):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f"**Initial Draft ({result.get('initial_score')}/10)**")
                    st.markdown(result["initial_briefing"])
                with c2:
                    st.markdown(f"**Revised Briefing ({result.get('final_score')}/10)**")
                    st.markdown(result["briefing"])

    with tab_sources:
        sources = result.get("sources", [])
        if not sources:
            st.info("No web sources were returned for this query.")
        for src in sources:
            scraped = src.get("scrape_status") == "scraped"
            badge_cls = "badge-ok" if scraped else "badge-muted"
            badge_txt = f"SCRAPED · {src.get('char_count', 0):,} chars" if scraped else src.get("scrape_status", "snippet").upper()
            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-header">
                        <span class="source-domain">{html.escape(src.get('domain', ''))}</span>
                        <span class="{badge_cls}">{html.escape(badge_txt)}</span>
                    </div>
                    <a class="source-title" href="{html.escape(src.get('url', '#'))}" target="_blank" rel="noopener noreferrer">
                        {html.escape(src.get('title', 'Untitled Source'))}
                    </a>
                    <div class="source-snippet">{html.escape(src.get('snippet', ''))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if src.get("scraped_text"):
                with st.expander(f"Inspect extracted text · {src.get('domain', 'source')}"):
                    st.text(src["scraped_text"])

    with tab_critique:
        if result.get("revised"):
            st.success(
                f"Auto-revision triggered: initial score {result.get('initial_score')}/10 "
                f"improved to {result.get('final_score')}/10."
            )
        else:
            st.info("Initial briefing met the quality threshold; no extra revision tokens spent.")

        st.markdown('<div class="brief-surface">', unsafe_allow_html=True)
        st.markdown(result["review"])
        st.markdown("</div>", unsafe_allow_html=True)

        if result.get("revised") and result.get("initial_review"):
            with st.expander("View Initial Pre-Revision Critique"):
                st.markdown(result["initial_review"])

    with tab_telemetry:
        stages = result.get("stages", [])
        max_dur = max((s.get("duration_s", 0.1) for s in stages), default=1.0) or 1.0
        for stg in stages:
            pct = max(6, int((stg.get("duration_s", 0) / max_dur) * 100))
            st.markdown(
                f"""
                <div class="stage-row">
                    <div class="stage-top">
                        <span class="stage-name">{html.escape(stg['label'])}</span>
                        <span class="stage-meta">{html.escape(stg['model'])} · {stg['duration_s']}s</span>
                    </div>
                    <div class="bar-track"><div class="bar-fill" style="width:{pct}%;"></div></div>
                    <div style="font-size:0.82rem;color:#94A3B8;">{html.escape(stg['summary'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.expander("Inspect Distilled Evidence Digest (Token-Compressed Context)"):
            st.markdown(result.get("distilled_evidence", ""))


def main() -> None:
    _init_session_state()
    config = _render_sidebar()
    _render_hero()

    st.markdown("**Quick Showcase Prompts**")
    demo_cols = st.columns(3)
    for idx, demo in enumerate(_DEMO_TOPICS):
        if demo_cols[idx].button(demo, key=f"demo_{idx}", width="stretch"):
            st.session_state.topic_input = demo

    with st.form("research_form", clear_on_submit=False):
        input_col, btn_col = st.columns([4.4, 1.1])
        with input_col:
            topic = st.text_input(
                "Research Topic",
                key="topic_input",
                placeholder="e.g., Multi-agent orchestration patterns with LangGraph and MCP",
                label_visibility="collapsed",
            )
        with btn_col:
            submitted = st.form_submit_button("Run Research", type="primary", width="stretch")

    if submitted:
        if not topic.strip():
            st.warning("Enter a research topic or click one of the showcase prompts above.")
        elif not config["provider_status"]["tavily"]:
            st.error("TAVILY_API_KEY is missing in .env.")
        elif not (config["provider_status"]["gemini"] or config["provider_status"]["groq"]):
            st.error("Add GEMINI_API_KEY or GROQ_API_KEY in .env before running.")
        else:
            preference: ProviderPreference = config["preference"]
            with st.status(f"Executing research pipeline for: {topic.strip()}", expanded=True) as status_box:
                def handle_stage(stage: dict[str, Any]) -> None:
                    st.write(
                        f"**{stage['label']}** — `{stage['model']}` · `{stage['duration_s']}s` ({stage['summary']})"
                    )

                try:
                    result = execute_research_workflow(
                        topic,
                        max_results=config["max_results"],
                        max_scrape_pages=config["max_scrape_pages"],
                        preference=preference,
                        auto_revise=config["auto_revise"],
                        revision_threshold=config["revision_threshold"],
                        on_stage=handle_stage,
                    )
                    status_box.update(
                        label=f"Completed in {result['total_duration_s']}s",
                        state="complete",
                        expanded=False,
                    )
                    st.session_state.active_result = result
                    st.session_state.history.append(result)
                except Exception as exc:
                    status_box.update(label="Pipeline failed", state="error", expanded=True)
                    st.error(str(exc))

    if st.session_state.active_result is not None:
        _render_kpis(st.session_state.active_result)
        _render_result_tabs(st.session_state.active_result)
    else:
        st.info("Select a showcase prompt or enter any research question above to generate a verified briefing.")


if __name__ == "__main__":
    main()
