# Multi-Agent Research Assistant

An automated web research pipeline built with LangChain, Tavily, Google Gemini, Groq, and Streamlit. Given a topic, it gathers recent web sources, scrapes full article text concurrently, distills the evidence, drafts a structured briefing, and runs an editorial review pass that triggers a targeted rewrite if the draft falls short of a quality threshold.

## Why It Is Built This Way

Most tutorial research agents burn through free-tier API quotas quickly because they wrap every step in multi-turn tool-calling loops and send raw HTML or long search payloads between agents. This project is structured to stay reliable on free Gemini and Groq tiers:

- **Direct search and concurrent scraping before LLM calls**: Instead of letting an LLM decide how to search and read step by step, `web_tools.py` calls Tavily directly, fetches the top pages concurrently with `aiohttp`, strips navigation/boilerplate tags with BeautifulSoup, and passes one compressed evidence block to the model.
- **Role-based routing with automatic failover**: Fast, lower-cost models (`qwen/qwen3.8-27b` on Groq, `gemini-3.5-flash-lite` on Gemini) handle evidence distillation and critique, while higher-capacity models (`gemini-2.5-flash`, `openai/gpt-oss-120b`) handle synthesis and revision. If one provider hits a rate limit or returns a temporary `503`, `model_router.py` automatically falls back to the next candidate.
- **Conditional revision gate**: The reviewer scores each draft out of 10. Only drafts below the configured threshold (default `8/10`) trigger a revision pass, avoiding unnecessary token usage on solid first drafts.

## Workflow

1. **Discovery and Scraping (`web_tools.py`)**  
   Queries Tavily for up to 4-6 sources and scrapes the top pages concurrently using `aiohttp` and `lxml`. If an initial page fails to load or returns non-HTML content, a backup URL from the search results is tried automatically.
2. **Evidence Distillation (`research_team.py`)**  
   Compresses the raw search snippets and scraped page text into a short, citation-backed digest.
3. **Drafting (`research_team.py`)**  
   Produces a Markdown briefing organized into Overview, Core Insights, Practical Takeaways, and Reference Links.
4. **Editorial Review and Optional Revision (`research_team.py`, `main.py`)**  
   Scores the draft out of 10 and lists concrete gaps. If auto-revision is enabled and the score is below the threshold, a second pass updates the draft using the critique and re-checks the score.

## Project Structure

```text
.
├── app.py                  # Streamlit web interface and session history
├── main.py                 # Workflow orchestrator and CLI entry point
├── model_router.py         # Gemini and Groq model routing and failover logic
├── research_team.py        # Prompts, drafting, critique, and revision functions
├── web_tools.py            # Tavily search client and async HTML scraper
├── .streamlit/config.toml  # Dark theme and headless server configuration
├── pyproject.toml          # Project metadata and dependencies
├── requirements.txt        # Python package requirements
└── .env                    # Local API keys (gitignored)
```

## Setup

### 1. Create a virtual environment and install dependencies

Using `uv`:

```bash
uv venv .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
```

Or with standard `pip`:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API keys

Create a `.env` file in the project root:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Note: `model_router.py` reads `GROQ_API_KEY` (and also accepts `GROK_API_KEY` if already set). At least one LLM key (Gemini or Groq) and `TAVILY_API_KEY` are required.

## Usage

### Streamlit Web App

```bash
streamlit run app.py
```

The UI lets you choose the routing mode (Hybrid, Gemini primary, or Groq primary), adjust source count and concurrent scrape depth, toggle the auto-revision threshold, inspect scraped source text, view stage-by-stage timing, and export briefings as Markdown or JSON.

### Command Line

```bash
python main.py
```

Enter a research topic when prompted to run the pipeline directly in the terminal.

## Tech Stack

- Python 3.11+
- LangChain (`langchain-core`, `langchain-google-genai`, `langchain-groq`)
- Tavily Python SDK
- `aiohttp`, `beautifulsoup4`, `lxml`
- Pydantic, Rich, Streamlit
