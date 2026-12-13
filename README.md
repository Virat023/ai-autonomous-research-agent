# AI Autonomous Research & Analyst Agent

A local-first Python CLI agent that decomposes a research topic into sub-queries, gathers domain-diverse web sources concurrently, ranks relevant article passages, and synthesizes a cited Markdown report using a local LLM (`Ollama`).

## Key Features

- **Multi-step query planning:** Expands a topic into focused keyword sub-queries to cover mechanisms, applications, and limitations.
- **Concurrent retrieval & URL hygiene:** Fetches candidate pages in parallel (`ThreadPoolExecutor`), filters unverified/ad links and broken relative proxy URLs, and deduplicates results by domain.
- **Passage ranking & clean extraction:** Extracts `<article>` / `<main>` paragraphs (stripping scraped footnotes), ranks ~450-character chunks by query relevance, and falls back to search snippets when pages block scraping (`403`).
- **Citation & grounding checks:** Validates required report sections (`Summary`, `Key findings`, `Conclusion`), verifies `[n]` citation indices, flags low keyword-overlap claims, and supports an optional `--verify` LLM audit pass.
- **Local-first & reproducible:** Runs on `Ollama` (`qwen3:1.7b` default, configurable via `--model`) with zero paid API keys and includes an automated multi-topic benchmark (`research_agent.eval`).

## Architecture

~~~mermaid
flowchart LR
    A["Topic (CLI / Prompt)"] --> B["Sub-Query Planner (Ollama)"]
    B --> C["Web Search (ddgs) + Domain Dedup"]
    C --> D["Concurrent Extraction + Passage Ranking"]
    D --> E["Report Synthesis (Ollama)"]
    E --> F["Citation, Overlap & --verify Checks"]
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

Optional CLI flags (`--max-results`, `--model`, `--verify`, `--output`):

~~~powershell
uv run research-agent "electric vehicle battery recycling" --max-results 4 --model qwen3:1.7b --verify --output reports\ev-batteries.md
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

- `RESEARCH_AGENT_MODEL` (default: `qwen3:1.7b`)
- `RESEARCH_AGENT_SEARCH_MAX_RESULTS` (default: `5`)
- `RESEARCH_AGENT_PAGE_FETCH_TIMEOUT_SECONDS` (default: `10`)
