from __future__ import annotations

import asyncio
import concurrent.futures
from urllib.parse import urlparse

import aiohttp
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from pydantic import BaseModel
from tavily import TavilyClient

from model_router import get_tavily_api_key

load_dotenv()

_NOISE_TAGS = ["script", "style", "nav", "footer", "header", "aside", "form", "noscript", "svg"]
_MAX_SNIPPET_CHARS = 240
_MAX_PAGE_CHARS = 2000
_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; SaimTecResearchBot/1.0)"}


class SourceItem(BaseModel):
    """Structured metadata and extracted content for a discovered web source."""

    title: str
    url: str
    domain: str
    snippet: str
    scraped_text: str = ""
    scrape_status: str = "snippet_only"
    char_count: int = 0


def _extract_domain(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc.removeprefix("www.") or url


def _clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(_NOISE_TAGS):
        tag.decompose()
    return " ".join(soup.get_text(separator=" ", strip=True).split())[:_MAX_PAGE_CHARS]


def search_tavily_sources(topic_query: str, max_results: int = 4) -> list[SourceItem]:
    """Search the web directly via Tavily without spending an LLM tool-calling round-trip."""
    api_key = get_tavily_api_key()
    if not api_key:
        raise RuntimeError("TAVILY_API_KEY is not configured in .env or Streamlit Secrets.")

    client = TavilyClient(api_key=api_key)
    response = client.search(query=topic_query, max_results=max_results)
    items: list[SourceItem] = []

    for hit in response.get("results", []):
        url = (hit.get("url") or "").strip()
        if not url:
            continue
        title = (hit.get("title") or "Untitled Source").strip()
        snippet = " ".join((hit.get("content") or "").split())[:_MAX_SNIPPET_CHARS]
        items.append(
            SourceItem(
                title=title,
                url=url,
                domain=_extract_domain(url),
                snippet=snippet,
            )
        )
    return items


async def _fetch_single_source(
    session: aiohttp.ClientSession,
    source: SourceItem,
) -> SourceItem:
    try:
        async with session.get(source.url, headers=_HEADERS, allow_redirects=True) as resp:
            if resp.status >= 400:
                return source.model_copy(update={"scrape_status": f"http_{resp.status}"})
            content_type = resp.headers.get("Content-Type", "")
            if "text/html" not in content_type and "application/xhtml" not in content_type:
                return source.model_copy(update={"scrape_status": "skipped_non_html"})
            raw_html = await resp.text(errors="ignore")
            cleaned = _clean_html(raw_html)
            if not cleaned:
                return source.model_copy(update={"scrape_status": "empty_body"})
            return source.model_copy(
                update={
                    "scraped_text": cleaned,
                    "scrape_status": "scraped",
                    "char_count": len(cleaned),
                }
            )
    except Exception:
        return source.model_copy(update={"scrape_status": "fetch_failed"})


async def _scrape_batch(sources: list[SourceItem], max_pages: int) -> list[SourceItem]:
    if not sources or max_pages <= 0:
        return sources

    timeout = aiohttp.ClientTimeout(total=10)
    connector = aiohttp.TCPConnector(limit=6)
    targets = sources[:max_pages]
    remaining = sources[max_pages:]

    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        scraped_targets = await asyncio.gather(*[_fetch_single_source(session, s) for s in targets])

    succeeded = sum(1 for item in scraped_targets if item.scrape_status == "scraped")
    if succeeded == 0 and remaining:
        async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
            backup = await _fetch_single_source(session, remaining[0])
            remaining = [backup, *remaining[1:]]

    return [*scraped_targets, *remaining]


def scrape_sources_concurrently(sources: list[SourceItem], max_pages: int = 2) -> list[SourceItem]:
    """Fetch top candidate URLs concurrently, safely handling active event loops."""
    coro = _scrape_batch(sources, max_pages=max_pages)
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, coro).result()


def format_sources_for_prompt(sources: list[SourceItem]) -> str:
    """Serialize discovered snippets and extracted page text into a compact prompt block."""
    blocks: list[str] = []
    for idx, src in enumerate(sources, start=1):
        lines = [
            f"[{idx}] {src.title} ({src.domain})",
            f"URL: {src.url}",
            f"Snippet: {src.snippet}",
        ]
        if src.scraped_text:
            lines.append(f"Extracted Text: {src.scraped_text}")
        blocks.append("\n".join(lines))
    return "\n\n---\n\n".join(blocks)
