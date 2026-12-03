"""Provider routing, Streamlit secrets sync, and cross-provider failover for Gemini and Groq."""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any, Literal

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

load_dotenv()

RouteKind = Literal["fast", "quality"]
ProviderPreference = Literal["hybrid", "gemini", "groq"]

_KNOWN_KEYS = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GROQ_API_KEY", "GROK_API_KEY", "TAVILY_API_KEY")


_LAST_SECRETS_ERROR: str | None = None


def _lookup_streamlit_secrets() -> dict[str, str]:
    global _LAST_SECRETS_ERROR
    found: dict[str, str] = {}
    try:
        import streamlit as st

        raw = st.secrets.to_dict() if hasattr(st.secrets, "to_dict") else dict(st.secrets)
        _LAST_SECRETS_ERROR = None
        for key, value in raw.items():
            if isinstance(value, str) and value.strip():
                found[str(key).strip().upper()] = value.strip()
            elif isinstance(value, Mapping):
                for sub_key, sub_val in value.items():
                    if isinstance(sub_val, str) and sub_val.strip():
                        found[str(sub_key).strip().upper()] = sub_val.strip()
    except Exception as exc:
        _LAST_SECRETS_ERROR = f"{type(exc).__name__}: {str(exc).splitlines()[0][:140]}"
    return found


def get_secrets_diagnostic() -> str | None:
    """Return a safe diagnostic message if Streamlit Secrets failed to load."""
    sync_secrets_to_env()
    return _LAST_SECRETS_ERROR


def sync_secrets_to_env() -> None:
    """Populate os.environ from Streamlit secrets when running on Streamlit Cloud."""
    for key, value in _lookup_streamlit_secrets().items():
        if not os.getenv(key):
            os.environ[key] = value


def get_secret(name: str) -> str | None:
    """Resolve a secret from environment variables or Streamlit Cloud secrets."""
    val = os.getenv(name)
    if val and val.strip():
        return val.strip()
    sync_secrets_to_env()
    val = os.getenv(name)
    if val and val.strip():
        return val.strip()
    return _lookup_streamlit_secrets().get(name.upper())


def get_gemini_api_key() -> str | None:
    """Return the Gemini API key from GEMINI_API_KEY or GOOGLE_API_KEY."""
    return get_secret("GEMINI_API_KEY") or get_secret("GOOGLE_API_KEY")


def get_groq_api_key() -> str | None:
    """Return the Groq API key from GROQ_API_KEY or GROK_API_KEY."""
    return get_secret("GROQ_API_KEY") or get_secret("GROK_API_KEY")


def get_tavily_api_key() -> str | None:
    """Return the Tavily API key from environment or Streamlit secrets."""
    return get_secret("TAVILY_API_KEY")


def get_provider_status() -> dict[str, bool]:
    """Return configuration status flags for required API keys without exposing secrets."""
    sync_secrets_to_env()
    return {
        "gemini": bool(get_gemini_api_key()),
        "groq": bool(get_groq_api_key()),
        "tavily": bool(get_tavily_api_key()),
    }


def extract_text(content: Any) -> str:
    """Normalize string or structured block content into plain text."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(item.get("text", ""))
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(p for p in parts if p).strip()
    return str(content).strip()


def _build_candidates(
    route: RouteKind,
    preference: ProviderPreference = "hybrid",
) -> list[tuple[str, BaseChatModel]]:
    """Build ordered (label, model) failover chain based on route and provider preference."""
    sync_secrets_to_env()
    gemini_key = get_gemini_api_key()
    groq_key = get_groq_api_key()

    max_out = 950 if route == "fast" else 1500
    pool: dict[str, tuple[str, BaseChatModel]] = {}

    if groq_key:
        pool["groq_qwen"] = (
            "groq:qwen/qwen3.8-27b",
            ChatGroq(model="qwen/qwen3.8-27b", api_key=groq_key, temperature=0, max_tokens=max_out),
        )
        pool["groq_oss"] = (
            "groq:openai/gpt-oss-120b",
            ChatGroq(model="openai/gpt-oss-120b", api_key=groq_key, temperature=0, max_tokens=max_out),
        )
    if gemini_key:
        pool["gemini_lite"] = (
            "gemini:gemini-3.5-flash-lite",
            ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", api_key=gemini_key, max_tokens=max_out),
        )
        pool["gemini_flash"] = (
            "gemini:gemini-2.5-flash",
            ChatGoogleGenerativeAI(model="gemini-2.5-flash", api_key=gemini_key, max_tokens=max_out),
        )

    if preference == "gemini":
        order = (
            ["gemini_lite", "gemini_flash", "groq_qwen", "groq_oss"]
            if route == "fast"
            else ["gemini_flash", "gemini_lite", "groq_oss", "groq_qwen"]
        )
    elif preference == "groq":
        order = (
            ["groq_qwen", "groq_oss", "gemini_lite", "gemini_flash"]
            if route == "fast"
            else ["groq_oss", "groq_qwen", "gemini_flash", "gemini_lite"]
        )
    else:
        order = (
            ["groq_qwen", "gemini_lite", "groq_oss", "gemini_flash"]
            if route == "fast"
            else ["gemini_flash", "groq_oss", "gemini_lite", "groq_qwen"]
        )

    candidates = [pool[key] for key in order if key in pool]
    if not candidates:
        raise RuntimeError("Missing LLM credentials. Configure GEMINI_API_KEY or GROQ_API_KEY.")
    return candidates


def invoke_prompt_with_fallback(
    prompt: ChatPromptTemplate,
    variables: dict[str, Any],
    route: RouteKind = "quality",
    preference: ProviderPreference = "hybrid",
) -> tuple[str, str]:
    """Execute a prompt across ordered provider candidates until one returns non-empty text."""
    errors: list[str] = []
    parser = StrOutputParser()

    for label, llm in _build_candidates(route=route, preference=preference):
        try:
            chain = prompt | llm | parser
            text = extract_text(chain.invoke(variables))
            if text:
                return text, label
            errors.append(f"{label}: empty response")
        except Exception as exc:
            errors.append(f"{label}: {type(exc).__name__}: {str(exc)[:160]}")

    raise RuntimeError("All LLM providers failed:\n" + "\n".join(errors))
