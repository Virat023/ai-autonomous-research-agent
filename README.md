# AI Autonomous Research & Analyst Agent

A local-first AI research assistant built in Python with [Ollama](https://ollama.com/), `ddgs` web search, and a [Streamlit](https://streamlit.io/) web interface. Given a topic, it plans complementary search queries, gathers domain-diverse web sources, extracts and ranks relevant passages concurrently, and generates a citation-linked Markdown report.

> **Scope note:** This tool is an exploratory research assistant rather than a fact-guaranteeing oracle. Bot-protected pages (`403 Forbidden`) fall back to search snippets, and compact local models (`qwen3:1.7b`) can occasionally miss nuances—always review cited sources directly for critical work.

## Key Features

- **Multi-Step Query Planning:** Decomposes a topic into focused search queries via `plan_subqueries` and deduplicates results by domain.
- **Concurrent Extraction & Chunk Ranking:** Fetches pages in parallel (`ThreadPoolExecutor`), cleans `<article>`/`<main>` content, strips scraped `[n]` footnotes, and ranks ~450-character passages (`select_relevant_excerpts`) up to 2,000 characters per source.
- **Citation & Grounding Checks:** Validates report structure (`Summary`, `Key findings`, `Conclusion`, `Sources`), strips out-of-range `[n]` citations, flags low lexical overlap (`find_unsupported_citations`), and supports an optional `--verify` LLM claim-checking pass.
- **CLI & Streamlit Web UI:** Run from the terminal (`research-agent`) or interactively in the browser (`app.py`) with selectable Ollama models (`--model` / `RESEARCH_AGENT_MODEL`) and one-click Markdown download.

## Quick Start

### 1. Install Dependencies
~~~powershell
uv sync
~~~

### 2. Run via CLI
~~~powershell
uv run research-agent "quantum computing"
uv run research-agent "quantum computing" --max-results 5 --model qwen3:1.7b --verify --output reports/quantum.md
~~~

### 3. Run the Streamlit Web UI
~~~powershell
uv run streamlit run app.py
~~~

## Testing & Evaluation

Run the offline unit test suite (**34 tests** across 11 test modules using `monkeypatch` mocks):

~~~powershell
uv run pytest
~~~

Run the live multi-topic benchmark:

~~~powershell
uv run python -m research_agent.eval
~~~

### Latest Benchmark Results (`qwen3:1.7b` on CPU)

| Topic | Status | Time (s) | Sources | Cited | Unique Domains | Low Overlap |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| solar energy | ok | 41.7 | 4 | 2 | 4 | no |
| quantum computing | ok | 33.7 | 3 | 2 | 3 | no |
| electric vehicle battery recycling | ok | 32.1 | 4 | 4 | 4 | no |

- **Topic selection:** The three topics in `src/research_agent/eval.py` span distinct STEM and sustainability domains to test query decomposition and cross-domain retrieval.
- **How `Low Overlap` is measured:** `find_unsupported_citations` in `src/research_agent/research.py` checks stopword-filtered keyword overlap between each cited statement and its referenced source excerpt (`no` means all cited statements met the overlap threshold).

## Known Limitations & Conclusion

- **Bot-protected & dynamic sites:** Static `httpx` requests receive `403 Forbidden` on sites such as Britannica, MDPI, and ScienceDirect (handled via search-snippet fallback) and cannot render JavaScript SPAs.
- **Context budget & rate limits:** Source excerpts are capped at 2,000 characters for fast CPU inference, and rapid back-to-back `ddgs` queries can trigger transient search timeouts or `429` rate limits.
- **Conclusion:** Together, the CLI, Streamlit UI, 34-test suite, and evaluation runner provide a reproducible, zero-API-cost workflow for local-first web research and cited Markdown synthesis.
