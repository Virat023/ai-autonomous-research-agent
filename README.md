# AI Autonomous Research & Analyst Agent

A local-first Python CLI agent that decomposes a research topic into sub-queries, gathers domain-diverse web sources, extracts clean article text, and synthesizes a cited Markdown report using a local LLM (`Ollama`).

## Key Features

- **Multi-step query planning:** Expands a topic into focused follow-up search queries to cover mechanisms, applications, and limitations.
- **Domain-diverse retrieval & URL hygiene:** Filters unverified/ad links, skips broken relative proxy URLs, and deduplicates results by domain.
- **Clean article extraction:** Prefers `<article>` / `<main>` paragraph blocks over navigation/banners and falls back to search snippets when pages block scraping (`403`), logging any gaps under `## Limitations`.
- **Citation & grounding checks:** Validates required report sections (`Summary`, `Key findings`, `Conclusion`), verifies `[n]` citation indices, and flags claims with zero content-word overlap against their cited source.
- **Local-first & reproducible:** Runs on `Ollama` (`qwen3:1.7b`) with zero paid API keys and includes an automated multi-topic evaluation script (`research_agent.eval`).

## Architecture

~~~mermaid
flowchart LR
    A["Topic (CLI / Prompt)"] --> B["Sub-Query Planner (Ollama)"]
    B --> C["Web Search (ddgs) + Domain Dedup"]
    C --> D["Page Extraction (httpx + BeautifulSoup)"]
    D --> E["Report Synthesis (Ollama qwen3:1.7b)"]
    E --> F["Citation & Overlap Validation"]
    F --> G["Markdown Report (reports/)"]
~~~

## Setup

1. **Install dependencies** with [`uv`](https://docs.astral.sh/uv/):
   ~~~powershell
   uv sync
   ~~~
2. **Pull the local model** in [Ollama](https://ollama.com/):
   ~~~powershell
   ollama pull qwen3:1.7b
   ~~~

## Usage

Run a research query (or omit the topic to be prompted interactively):

~~~powershell
uv run research-agent "quantum computing"
~~~

Optional CLI flags:

~~~powershell
uv run research-agent "electric vehicle battery recycling" --max-results 4 --output reports\ev-batteries.md
~~~

Run tests or the multi-topic evaluation benchmark:

~~~powershell
uv run pytest
uv run python -m research_agent.eval
~~~

## Benchmark Results (`qwen3:1.7b`, CPU)

| Topic | Status | Time (s) | Sources | Cited | Unique Domains | Low Overlap |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| solar energy | ok | 40.4 | 3 | 3 | 3 | no |
| quantum computing | ok | 51.3 | 5 | 3 | 5 | no |
| electric vehicle battery recycling | ok | 56.1 | 4 | 3 | 4 | no |

## Environment Variables

- `RESEARCH_AGENT_SEARCH_MAX_RESULTS` (default: `5`)
- `RESEARCH_AGENT_PAGE_FETCH_TIMEOUT_SECONDS` (default: `10`)
