from __future__ import annotations

import re

from langchain_core.prompts import ChatPromptTemplate

from model_router import ProviderPreference, invoke_prompt_with_fallback
from web_tools import SourceItem, format_sources_for_prompt

_DISTILL_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a precision research analyst. Extract only verifiable facts, numbers, and mechanisms "
        "from the supplied sources. Keep output tight and cite exact URLs inline.",
    ),
    (
        "human",
        "Topic: {subject}\n\n"
        "Raw Source Material:\n{raw_sources}\n\n"
        "Produce a compact, high-signal evidence digest (max 320 words) with bulleted facts and source URLs.",
    ),
])

_SYNTHESIS_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a senior technology research writer producing executive-ready briefings strictly grounded "
        "in the provided evidence.",
    ),
    (
        "human",
        "Write a clear, structured research briefing for:\n"
        "Subject: {subject}\n\n"
        "Distilled Evidence:\n{evidence}\n\n"
        "Available Source URLs:\n{urls}\n\n"
        "Use these exact Markdown sections:\n"
        "## Overview\n"
        "(Concise framing of what this is and why it matters)\n\n"
        "## Core Insights\n"
        "(At least 3 distinct, concrete findings with specific details)\n\n"
        "## Practical Takeaways\n"
        "(Actionable implications, risks, or adoption guidance)\n\n"
        "## Reference Links\n"
        "(Bullet list of exact URLs used)",
    ),
])

_REVIEW_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a rigorous editorial reviewer. Evaluate factual depth, nuance, balance (strengths + limitations), "
        "and clarity. Be specific and honest.",
    ),
    (
        "human",
        "Review this research briefing:\n\n{briefing}\n\n"
        "Respond in this exact structure:\n"
        "Quality Score: X/10\n\n"
        "What Works Well:\n"
        "- ...\n"
        "- ...\n\n"
        "Gaps to Fix:\n"
        "- ...\n"
        "- ...\n\n"
        "Bottom Line:\n"
        "...",
    ),
])

_REVISION_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a senior editor upgrading a research briefing based on peer review feedback. "
        "Fix every gap using only grounded facts from the evidence; do not invent claims.",
    ),
    (
        "human",
        "Subject: {subject}\n\n"
        "Current Draft:\n{draft}\n\n"
        "Editorial Feedback:\n{feedback}\n\n"
        "Verified Evidence:\n{evidence}\n\n"
        "Return an improved, complete briefing preserving the exact sections: "
        "## Overview, ## Core Insights, ## Practical Takeaways, and ## Reference Links.",
    ),
])


def distill_research_evidence(
    subject: str,
    sources: list[SourceItem],
    preference: ProviderPreference = "hybrid",
) -> tuple[str, str]:
    """Compress raw search snippets and scraped texts into a high-signal evidence digest."""
    raw_block = format_sources_for_prompt(sources)[:6500]
    return invoke_prompt_with_fallback(
        prompt=_DISTILL_PROMPT,
        variables={"subject": subject, "raw_sources": raw_block},
        route="fast",
        preference=preference,
    )


def draft_research_brief(
    subject: str,
    distilled_evidence: str,
    sources: list[SourceItem],
    preference: ProviderPreference = "hybrid",
) -> tuple[str, str]:
    """Draft the structured executive briefing from distilled evidence."""
    urls = "\n".join(f"- {src.url}" for src in sources)
    return invoke_prompt_with_fallback(
        prompt=_SYNTHESIS_PROMPT,
        variables={
            "subject": subject,
            "evidence": distilled_evidence[:3200],
            "urls": urls,
        },
        route="quality",
        preference=preference,
    )


def review_research_brief(
    briefing: str,
    preference: ProviderPreference = "hybrid",
) -> tuple[str, str]:
    """Score and critique the briefing using the editorial rubric."""
    return invoke_prompt_with_fallback(
        prompt=_REVIEW_PROMPT,
        variables={"briefing": briefing[:4000]},
        route="fast",
        preference=preference,
    )


def parse_quality_score(review_text: str) -> int | None:
    """Extract the integer X from 'Quality Score: X/10' if present."""
    match = re.search(r"Quality\s*Score\s*:\s*(\d{1,2})\s*/\s*10", review_text, re.IGNORECASE)
    if not match:
        return None
    score = int(match.group(1))
    return min(max(score, 0), 10)


def revise_research_brief(
    subject: str,
    draft: str,
    review_text: str,
    distilled_evidence: str,
    preference: ProviderPreference = "hybrid",
) -> tuple[str, str]:
    """Run a targeted revision pass addressing the reviewer's identified gaps."""
    return invoke_prompt_with_fallback(
        prompt=_REVISION_PROMPT,
        variables={
            "subject": subject,
            "draft": draft[:3800],
            "feedback": review_text[:1800],
            "evidence": distilled_evidence[:2600],
        },
        route="quality",
        preference=preference,
    )
