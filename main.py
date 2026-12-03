from __future__ import annotations

import time
from typing import Any, Callable

from rich.console import Console
from rich.panel import Panel

from model_router import ProviderPreference
from research_team import (
    distill_research_evidence,
    draft_research_brief,
    parse_quality_score,
    review_research_brief,
    revise_research_brief,
)
from web_tools import SourceItem, scrape_sources_concurrently, search_tavily_sources

console = Console()


def execute_research_workflow(
    subject: str,
    *,
    max_results: int = 4,
    max_scrape_pages: int = 2,
    preference: ProviderPreference = "hybrid",
    auto_revise: bool = True,
    revision_threshold: int = 8,
    on_stage: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Run the token-optimized research pipeline with concurrent scraping and optional auto-revision."""
    clean_subject = subject.strip()
    if not clean_subject:
        raise ValueError("Research topic cannot be empty.")

    workflow_start = time.perf_counter()
    stage_metrics: list[dict[str, Any]] = []
    models_used: dict[str, str] = {}

    def record_stage(step_id: str, label: str, model: str, route: str, elapsed: float, summary: str) -> None:
        entry = {
            "step_id": step_id,
            "label": label,
            "model": model,
            "route": route,
            "duration_s": round(elapsed, 2),
            "summary": summary,
        }
        stage_metrics.append(entry)
        if on_stage is not None:
            on_stage(entry)

    t0 = time.perf_counter()
    sources: list[SourceItem] = search_tavily_sources(clean_subject, max_results=max_results)
    sources = scrape_sources_concurrently(sources, max_pages=max_scrape_pages)
    scraped_ok = sum(1 for s in sources if s.scrape_status == "scraped")
    record_stage(
        "discover_scrape",
        "Web Discovery & Concurrent Scrape",
        "tavily + aiohttp",
        "tool",
        time.perf_counter() - t0,
        f"{len(sources)} sources found, {scraped_ok} pages scraped",
    )

    t1 = time.perf_counter()
    distilled_evidence, distill_model = distill_research_evidence(
        clean_subject,
        sources,
        preference=preference,
    )
    models_used["distiller"] = distill_model
    record_stage(
        "distill",
        "Evidence Distillation",
        distill_model,
        "fast",
        time.perf_counter() - t1,
        f"{len(distilled_evidence)} chars distilled",
    )

    t2 = time.perf_counter()
    initial_briefing, writer_model = draft_research_brief(
        clean_subject,
        distilled_evidence,
        sources,
        preference=preference,
    )
    models_used["writer"] = writer_model
    record_stage(
        "draft",
        "Executive Briefing Draft",
        writer_model,
        "quality",
        time.perf_counter() - t2,
        f"{len(initial_briefing)} chars drafted",
    )

    t3 = time.perf_counter()
    review, reviewer_model = review_research_brief(initial_briefing, preference=preference)
    models_used["reviewer"] = reviewer_model
    initial_score = parse_quality_score(review)
    record_stage(
        "review",
        "Editorial Quality Review",
        reviewer_model,
        "fast",
        time.perf_counter() - t3,
        f"Score: {initial_score}/10" if initial_score is not None else "Reviewed",
    )

    final_briefing = initial_briefing
    revised = False
    final_review = review
    final_score = initial_score

    if auto_revise and initial_score is not None and initial_score < revision_threshold:
        t4 = time.perf_counter()
        final_briefing, reviser_model = revise_research_brief(
            clean_subject,
            initial_briefing,
            review,
            distilled_evidence,
            preference=preference,
        )
        models_used["reviser"] = reviser_model
        revised = True
        record_stage(
            "revise",
            "Targeted Auto-Revision",
            reviser_model,
            "quality",
            time.perf_counter() - t4,
            f"Applied critique (initial score {initial_score}/10 < {revision_threshold}/10)",
        )

        t5 = time.perf_counter()
        final_review, recheck_model = review_research_brief(final_briefing, preference=preference)
        models_used["rechecker"] = recheck_model
        final_score = parse_quality_score(final_review)
        record_stage(
            "recheck",
            "Post-Revision Verification",
            recheck_model,
            "fast",
            time.perf_counter() - t5,
            f"Updated score: {final_score}/10" if final_score is not None else "Verified",
        )

    total_duration = round(time.perf_counter() - workflow_start, 2)
    return {
        "subject": clean_subject,
        "sources": [s.model_dump() for s in sources],
        "distilled_evidence": distilled_evidence,
        "initial_briefing": initial_briefing,
        "briefing": final_briefing,
        "initial_review": review,
        "review": final_review,
        "initial_score": initial_score,
        "final_score": final_score,
        "revised": revised,
        "stages": stage_metrics,
        "models_used": models_used,
        "total_duration_s": total_duration,
    }


def _render_cli_result(result: dict[str, Any]) -> None:
    console.print(Panel(result["distilled_evidence"], title="Distilled Evidence", border_style="cyan"))
    console.print(Panel(result["briefing"], title="Final Research Briefing", border_style="green"))
    console.print(Panel(result["review"], title="Editorial Quality Review", border_style="yellow"))
    console.print(
        f"[bold]Completed in {result['total_duration_s']}s[/bold] | "
        f"Revised: {result['revised']} | Models: {result['models_used']}"
    )


if __name__ == "__main__":
    user_topic = input("\nEnter a topic to research: ").strip()
    if not user_topic:
        console.print("[red]Please provide a non-empty topic.[/red]")
    else:
        output = execute_research_workflow(user_topic)
        _render_cli_result(output)
