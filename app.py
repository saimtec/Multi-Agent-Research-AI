"""Sleek 2-column Streamlit workstation for SaimTec Research AI."""

from __future__ import annotations

import html
import json
import os
import re
from typing import Any

import streamlit as st

from main import execute_research_workflow
from model_router import ProviderPreference, get_provider_status, sync_secrets_to_env

st.set_page_config(
    page_title="SaimTec Research AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

sync_secrets_to_env()

_CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse 68% 45% at 18% -8%, rgba(99, 102, 241, 0.18), transparent 70%),
        radial-gradient(ellipse 52% 38% at 88% 6%, rgba(56, 189, 248, 0.14), transparent 70%),
        #070B14;
    color: #F1F5F9;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] {
    background: rgba(7, 11, 20, 0.7);
    backdrop-filter: blur(8px);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1240px;
}

.brand-card {
    background: linear-gradient(145deg, rgba(16, 23, 40, 0.94), rgba(11, 16, 28, 0.94));
    border: 1px solid rgba(56, 189, 248, 0.18);
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 20px 45px -26px rgba(0, 0, 0, 0.9);
}

.brand-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.75rem;
    flex-wrap: wrap;
    margin-bottom: 0.45rem;
}

.brand-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.65rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #F8FAFC;
    margin: 0;
}

.brand-accent {
    background: linear-gradient(95deg, #38BDF8, #818CF8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.brand-sub {
    color: #94A3B8;
    font-size: 0.88rem;
    line-height: 1.48;
    margin: 0;
}

.status-strip {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    flex-wrap: wrap;
}

.status-chip-ok {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    color: #34D399;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(52, 211, 153, 0.28);
    border-radius: 999px;
    padding: 0.18rem 0.55rem;
}

.status-chip-off {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    color: #FB7185;
    background: rgba(251, 113, 133, 0.11);
    border: 1px solid rgba(251, 113, 133, 0.28);
    border-radius: 999px;
    padding: 0.18rem 0.55rem;
}

.field-eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #94A3B8;
    margin-bottom: 0.45rem;
}

.try-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #64748B;
    margin: 0.85rem 0 0.45rem 0;
}

.stTextInput > div > div > input {
    background-color: #131B2E !important;
    color: #F8FAFC !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 10px !important;
    padding: 0.72rem 0.95rem !important;
    font-size: 0.95rem !important;
}

.stTextInput > div > div > input:focus {
    border-color: #38BDF8 !important;
    box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.45) !important;
}

div[data-testid="stFormSubmitButton"] > button,
button[kind="primary"] {
    background: linear-gradient(95deg, #6366F1, #0EA5E9) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.96rem !important;
    padding: 0.68rem 1.2rem !important;
    box-shadow: 0 12px 28px -12px rgba(56, 189, 248, 0.65) !important;
    transition: transform 0.15s ease, filter 0.15s ease !important;
}

div[data-testid="stFormSubmitButton"] > button:hover,
button[kind="primary"]:hover {
    filter: brightness(1.08);
    transform: translateY(-1px);
}

button[kind="secondary"] {
    background: #0E1422 !important;
    color: #CBD5E1 !important;
    border: 1px solid rgba(148, 163, 184, 0.2) !important;
    border-radius: 8px !important;
    font-size: 0.78rem !important;
    padding: 0.4rem 0.55rem !important;
}

button[kind="secondary"]:hover {
    border-color: rgba(56, 189, 248, 0.6) !important;
    color: #F8FAFC !important;
}

.pipeline-heading {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0 0 0.85rem 0;
}

.pipe-card {
    background: #0E1422;
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-left: 3px solid #334155;
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.75rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.85rem;
}

.pipe-card.running {
    border-left: 3px solid #38BDF8;
    background: linear-gradient(90deg, rgba(56, 189, 248, 0.11), #0E1422 55%);
    border-color: rgba(56, 189, 248, 0.32);
}

.pipe-card.done {
    border-left: 3px solid #10B981;
    background: linear-gradient(90deg, rgba(16, 185, 129, 0.09), #0E1422 55%);
    border-color: rgba(16, 185, 129, 0.26);
}

.pipe-card.skipped {
    border-left: 3px solid #475569;
    opacity: 0.76;
}

.pipe-left {
    display: flex;
    flex-direction: column;
    gap: 0.2rem;
}

.pipe-title-row {
    display: flex;
    align-items: center;
    gap: 0.55rem;
}

.pipe-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    font-weight: 600;
    color: #38BDF8;
}

.pipe-name {
    font-weight: 600;
    font-size: 0.94rem;
    color: #F8FAFC;
}

.pipe-desc {
    font-size: 0.8rem;
    color: #94A3B8;
}

.pipe-right {
    text-align: right;
    flex-shrink: 0;
}

.pipe-state-idle {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    color: #64748B;
}

.pipe-state-running {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    font-weight: 600;
    color: #38BDF8;
}

.pipe-state-done {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    font-weight: 600;
    color: #34D399;
}

.pipe-model {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: #94A3B8;
    margin-top: 0.18rem;
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.85rem;
    margin: 1.35rem 0 1.25rem 0;
}

@media (max-width: 900px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

.kpi-card {
    background: #0E1422;
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 12px;
    padding: 0.9rem 1.05rem;
}

.kpi-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #64748B;
    margin-bottom: 0.3rem;
}

.kpi-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.45rem;
    font-weight: 700;
    color: #F8FAFC;
}

.kpi-note {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    color: #38BDF8;
    margin-top: 0.2rem;
}

.brief-surface {
    background: #0E1422;
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 1.45rem 1.7rem;
    margin-top: 0.5rem;
}

.source-card {
    background: #0E1422;
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 12px;
    padding: 0.95rem 1.1rem;
    margin-bottom: 0.75rem;
}

.source-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.4rem;
}

.source-domain {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.73rem;
    color: #38BDF8;
}

.badge-ok {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    color: #34D399;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(52, 211, 153, 0.28);
    border-radius: 999px;
    padding: 0.14rem 0.55rem;
}

.badge-muted {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    color: #94A3B8;
    background: rgba(148, 163, 184, 0.1);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 999px;
    padding: 0.14rem 0.55rem;
}

.source-title {
    font-weight: 600;
    font-size: 0.96rem;
    color: #F1F5F9;
    text-decoration: none;
}

.source-title:hover {
    color: #38BDF8;
    text-decoration: underline;
}

.source-snippet {
    color: #94A3B8;
    font-size: 0.86rem;
    line-height: 1.5;
    margin-top: 0.35rem;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 0.4rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.16);
}

.stTabs [data-baseweb="tab"] {
    background: #0E1422;
    border-radius: 8px 8px 0 0;
    padding: 0.5rem 0.95rem;
    color: #94A3B8;
}

.stTabs [aria-selected="true"] {
    background: rgba(56, 189, 248, 0.14) !important;
    color: #38BDF8 !important;
    border-bottom: 2px solid #38BDF8 !important;
}
</style>
"""


def _html(markup: str) -> str:
    """Strip leading whitespace per line so CommonMark never parses HTML as a code block."""
    return "\n".join(line.lstrip() for line in markup.strip().splitlines() if line.strip())


st.markdown(_html(_CUSTOM_CSS), unsafe_allow_html=True)

_DEMO_TOPICS = [
    "Quantum Computing 2026",
    "Groq LPU vs GPU",
    "Agentic vs GraphRAG",
]

_STAGE_BLUEPRINT = [
    ("discover_scrape", "01", "Scout & Async Scraper", "Tavily discovery + concurrent webpage extraction"),
    ("distill", "02", "Evidence Distiller", "Compresses sources into high-signal facts"),
    ("draft", "03", "Synthesis Writer", "Drafts structured executive research briefing"),
    ("review", "04", "Editorial Critic", "Scores depth, clarity, and identifies gaps"),
    ("revise", "05", "Auto-Revision Gate", "Upgrades draft if score falls below threshold"),
]


def _init_session_state() -> None:
    if "history" not in st.session_state:
        st.session_state.history = []
    if "active_result" not in st.session_state:
        st.session_state.active_result = None
    if "topic_input" not in st.session_state:
        st.session_state.topic_input = "Quantum Computing 2026"


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return slug[:48] or "research-briefing"


def _build_initial_stage_map(auto_revise: bool) -> dict[str, dict[str, str]]:
    stage_map: dict[str, dict[str, str]] = {}
    for step_id, _, _, default_desc in _STAGE_BLUEPRINT:
        status = "idle" if (step_id != "revise" or auto_revise) else "skipped"
        stage_map[step_id] = {
            "status": status,
            "desc": default_desc if status != "skipped" else "Auto-revision disabled in settings",
            "meta": "",
        }
    return stage_map


def _stage_map_from_result(result: dict[str, Any]) -> dict[str, dict[str, str]]:
    stage_map = _build_initial_stage_map(auto_revise=True)
    for stg in result.get("stages", []):
        sid = stg.get("step_id")
        if sid in stage_map:
            stage_map[sid] = {
                "status": "done",
                "desc": stg.get("summary", ""),
                "meta": f"{stg.get('model', '')} · {stg.get('duration_s', 0)}s",
            }
        elif sid == "recheck" and "revise" in stage_map:
            stage_map["revise"]["meta"] += f" → {stg.get('summary', '')}"
    if not result.get("revised"):
        score = result.get("initial_score")
        stage_map["revise"] = {
            "status": "skipped",
            "desc": f"Score {score}/10 passed quality gate" if score is not None else "No revision needed",
            "meta": "SKIPPED",
        }
    return stage_map


def _render_pipeline_cards(placeholder: Any, stage_map: dict[str, dict[str, str]]) -> None:
    blocks = ['<div class="pipeline-heading">Pipeline</div>']
    for step_id, num, title, _ in _STAGE_BLUEPRINT:
        info = stage_map.get(step_id, {"status": "idle", "desc": "", "meta": ""})
        status = info["status"]
        card_cls = f"pipe-card {status}" if status in {"running", "done", "skipped"} else "pipe-card"

        if status == "done":
            right_top = '<span class="pipe-state-done">✓ DONE</span>'
        elif status == "running":
            right_top = '<span class="pipe-state-running">● RUNNING</span>'
        elif status == "skipped":
            right_top = '<span class="pipe-state-idle">SKIPPED</span>'
        else:
            right_top = '<span class="pipe-state-idle">READY</span>'

        meta_html = f'<div class="pipe-model">{html.escape(info["meta"])}</div>' if info.get("meta") else ""
        blocks.append(
            _html(
                f"""
                <div class="{card_cls}">
                <div class="pipe-left">
                <div class="pipe-title-row">
                <span class="pipe-num">{num}</span>
                <span class="pipe-name">{html.escape(title)}</span>
                </div>
                <div class="pipe-desc">{html.escape(info['desc'])}</div>
                </div>
                <div class="pipe-right">
                {right_top}
                {meta_html}
                </div>
                </div>
                """
            )
        )
    placeholder.markdown("\n".join(blocks), unsafe_allow_html=True)


def _render_sidebar() -> dict[str, Any]:
    with st.sidebar:
        st.markdown("### ⚡ Engine Settings")
        st.caption("Configure routing, scraping depth, and quality gate")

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
        auto_revise = st.toggle("Enable Auto-Revision Gate", value=True)
        revision_threshold = st.slider(
            "Revise When Score <",
            min_value=6,
            max_value=9,
            value=8,
            disabled=not auto_revise,
        )

        with st.expander("API Keys (Session Override)"):
            g_in = st.text_input("GEMINI_API_KEY", type="password", placeholder="Paste if not in Secrets")
            q_in = st.text_input("GROQ_API_KEY", type="password", placeholder="Paste if not in Secrets")
            t_in = st.text_input("TAVILY_API_KEY", type="password", placeholder="Paste if not in Secrets")
            if g_in.strip():
                os.environ["GEMINI_API_KEY"] = g_in.strip()
            if q_in.strip():
                os.environ["GROQ_API_KEY"] = q_in.strip()
            if t_in.strip():
                os.environ["TAVILY_API_KEY"] = t_in.strip()

        if st.session_state.history:
            st.divider()
            st.markdown("#### Session History")
            for idx, item in enumerate(reversed(st.session_state.history[-6:])):
                score = item.get("final_score")
                tag = f"{score}/10" if score is not None else "Done"
                if st.button(f"{tag} · {item['subject'][:32]}", key=f"hist_{idx}", width="stretch"):
                    st.session_state.active_result = item
                    st.rerun()

    status = get_provider_status()
    return {
        "preference": route_choice,
        "max_results": max_results,
        "max_scrape_pages": max_scrape_pages,
        "auto_revise": auto_revise,
        "revision_threshold": revision_threshold,
        "provider_status": status,
    }


def _render_brand_card(status: dict[str, bool]) -> None:
    chips = []
    for label, key in [("Gemini", "gemini"), ("Groq", "groq"), ("Tavily", "tavily")]:
        cls = "status-chip-ok" if status[key] else "status-chip-off"
        dot = "●" if status[key] else "○"
        chips.append(f'<span class="{cls}">{dot} {label}</span>')

    st.markdown(
        _html(
            f"""
            <div class="brand-card">
            <div class="brand-top">
            <h1 class="brand-name">SaimTec <span class="brand-accent">Research AI</span></h1>
            <div class="status-strip">{''.join(chips)}</div>
            </div>
            <p class="brand-sub">
            Autonomous multi-agent research pipeline with concurrent web scraping, Gemini &amp; Groq failover,
            and an automated editorial critique loop.
            </p>
            </div>
            """
        ),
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
        _html(
            f"""
            <div class="kpi-grid">
            <div class="kpi-card">
            <div class="kpi-label">Editorial Score</div>
            <div class="kpi-value">{html.escape(score_val)}</div>
            <div class="kpi-note">{html.escape(score_note)}</div>
            </div>
            <div class="kpi-card">
            <div class="kpi-label">Sources Grounded</div>
            <div class="kpi-value">{scraped_ok}/{len(sources)}</div>
            <div class="kpi-note">{total_chars:,} chars extracted</div>
            </div>
            <div class="kpi-card">
            <div class="kpi-label">Total Latency</div>
            <div class="kpi-value">{result.get('total_duration_s', 0)}s</div>
            <div class="kpi-note">{len(result.get('stages', []))} completed stages</div>
            </div>
            <div class="kpi-card">
            <div class="kpi-label">Active Stack</div>
            <div class="kpi-value" style="font-size:1.25rem;padding-top:0.15rem;">{html.escape(provider_text)}</div>
            <div class="kpi-note">{len(result.get('models_used', {}))} LLM calls total</div>
            </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def _render_result_tabs(result: dict[str, Any]) -> None:
    tab_brief, tab_sources, tab_critique, tab_evidence = st.tabs([
        "Executive Briefing",
        "Sources & Scrapes",
        "Editorial Critique",
        "Evidence Digest",
    ])

    with tab_brief:
        dl1, dl2, _ = st.columns([1.15, 1.15, 3.7])
        slug = _slugify(result["subject"])
        with dl1:
            st.download_button(
                "Download Markdown",
                data=result["briefing"],
                file_name=f"{slug}.md",
                mime="text/markdown",
                width="stretch",
            )
        with dl2:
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
                    st.markdown(f"**Revised Final ({result.get('final_score')}/10)**")
                    st.markdown(result["briefing"])

    with tab_sources:
        sources = result.get("sources", [])
        if not sources:
            st.info("No web sources were returned.")
        for src in sources:
            scraped = src.get("scrape_status") == "scraped"
            badge_cls = "badge-ok" if scraped else "badge-muted"
            badge_txt = f"SCRAPED · {src.get('char_count', 0):,} chars" if scraped else src.get("scrape_status", "snippet").upper()
            st.markdown(
                _html(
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
                    """
                ),
                unsafe_allow_html=True,
            )
            if src.get("scraped_text"):
                with st.expander(f"Inspect extracted text · {src.get('domain', 'source')}"):
                    st.text(src["scraped_text"])

    with tab_critique:
        if result.get("revised"):
            st.success(
                f"Auto-revision improved/checked draft: {result.get('initial_score')}/10 → {result.get('final_score')}/10."
            )
        else:
            st.info("Initial briefing met the quality gate; no extra revision tokens spent.")

        st.markdown('<div class="brief-surface">', unsafe_allow_html=True)
        st.markdown(result["review"])
        st.markdown("</div>", unsafe_allow_html=True)

        if result.get("revised") and result.get("initial_review"):
            with st.expander("View Initial Pre-Revision Critique"):
                st.markdown(result["initial_review"])

    with tab_evidence:
        st.markdown('<div class="brief-surface">', unsafe_allow_html=True)
        st.markdown(result.get("distilled_evidence", ""))
        st.markdown("</div>", unsafe_allow_html=True)


def main() -> None:
    _init_session_state()
    config = _render_sidebar()

    left_col, right_col = st.columns([1.05, 1.15], gap="large")

    with left_col:
        _render_brand_card(config["provider_status"])

        with st.form("research_form", clear_on_submit=False):
            st.markdown('<div class="field-eyebrow">Research Topic</div>', unsafe_allow_html=True)
            topic = st.text_input(
                "Research Topic",
                key="topic_input",
                placeholder="Enter any technical, market, or scientific topic...",
                label_visibility="collapsed",
            )
            submitted = st.form_submit_button("⚡ Run Research Pipeline", type="primary", width="stretch")

        st.markdown('<div class="try-label">Try →</div>', unsafe_allow_html=True)
        chip_cols = st.columns(3, gap="small")
        for idx, demo in enumerate(_DEMO_TOPICS):
            if chip_cols[idx].button(demo, key=f"demo_{idx}", width="stretch"):
                st.session_state.topic_input = demo
                st.rerun()

        with st.expander("Routing & Quality Controls", expanded=False):
            st.caption(
                f"Active Mode: **{config['preference'].upper()}** · "
                f"Sources: **{config['max_results']}** · "
                f"Scrapes: **{config['max_scrape_pages']}** · "
                f"Auto-Revise: **{'On (< ' + str(config['revision_threshold']) + '/10)' if config['auto_revise'] else 'Off'}** "
                "(open left sidebar to adjust or override API keys)"
            )

    with right_col:
        pipeline_placeholder = st.empty()
        if st.session_state.active_result is not None and not submitted:
            _render_pipeline_cards(pipeline_placeholder, _stage_map_from_result(st.session_state.active_result))
        else:
            _render_pipeline_cards(pipeline_placeholder, _build_initial_stage_map(config["auto_revise"]))

    if submitted:
        if not topic.strip():
            st.warning("Enter a research topic or click one of the example prompts.")
        elif not config["provider_status"]["tavily"]:
            st.error("TAVILY_API_KEY is missing. Add it to Streamlit Secrets or the sidebar API Keys override.")
        elif not (config["provider_status"]["gemini"] or config["provider_status"]["groq"]):
            st.error("Add GEMINI_API_KEY or GROQ_API_KEY to Streamlit Secrets or the sidebar API Keys override.")
        else:
            live_stages = _build_initial_stage_map(config["auto_revise"])
            live_stages["discover_scrape"]["status"] = "running"
            _render_pipeline_cards(pipeline_placeholder, live_stages)

            next_map = {
                "discover_scrape": "distill",
                "distill": "draft",
                "draft": "review",
            }

            def handle_stage(stage: dict[str, Any]) -> None:
                sid = stage["step_id"]
                if sid in live_stages:
                    live_stages[sid] = {
                        "status": "done",
                        "desc": stage["summary"],
                        "meta": f"{stage['model']} · {stage['duration_s']}s",
                    }
                    nxt = next_map.get(sid)
                    if nxt:
                        live_stages[nxt]["status"] = "running"
                    elif sid == "review" and config["auto_revise"]:
                        score_match = re.search(r"(\d+)/10", stage["summary"])
                        if score_match and int(score_match.group(1)) < config["revision_threshold"]:
                            live_stages["revise"]["status"] = "running"
                elif sid == "recheck":
                    live_stages["revise"]["meta"] += f" → {stage['summary']}"
                _render_pipeline_cards(pipeline_placeholder, live_stages)

            try:
                preference: ProviderPreference = config["preference"]
                result = execute_research_workflow(
                    topic,
                    max_results=config["max_results"],
                    max_scrape_pages=config["max_scrape_pages"],
                    preference=preference,
                    auto_revise=config["auto_revise"],
                    revision_threshold=config["revision_threshold"],
                    on_stage=handle_stage,
                )
                _render_pipeline_cards(pipeline_placeholder, _stage_map_from_result(result))
                st.session_state.active_result = result
                st.session_state.history.append(result)
            except Exception as exc:
                st.error(f"Pipeline execution failed: {exc}")

    if st.session_state.active_result is not None:
        _render_kpis(st.session_state.active_result)
        _render_result_tabs(st.session_state.active_result)


if __name__ == "__main__":
    main()
