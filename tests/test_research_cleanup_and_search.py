import research_agent.research as research_mod
import research_agent.search as search_mod


def test_research_topic_strips_duplicate_reference_lines(monkeypatch):
    monkeypatch.setattr(
        research_mod,
        "search_web",
        lambda query, max_results=5: [
            {
                "title": "Source One",
                "url": "https://example.com/one",
                "snippet": "Edge models reduce latency and memory footprint.",
            }
        ],
    )
    monkeypatch.setattr(
        research_mod,
        "extract_page_text",
        lambda url: "Edge models reduce latency and memory footprint on constrained devices.",
    )
    monkeypatch.setattr(research_mod, "find_unsupported_citations", lambda findings, sources: [])

    raw_model_output = (
        "## Summary\n"
        "Edge models cut latency and memory use [1].\n\n"
        "## Key findings\n"
        "- Quantized models fit tighter memory budgets [1].\n\n"
        "## Conclusion\n"
        "Compact models suit edge deployment [1].\n\n"
        "[1] Source One"
    )

    def fake_generate(prompt, model=None):
        if "Write a concise Markdown report" in prompt:
            return raw_model_output
        return "Edge inference"

    monkeypatch.setattr(research_mod, "generate_response", fake_generate)

    report = research_mod.research_topic("Edge inference")
    body_before_sources = report.split("## Sources", 1)[0]
    assert "[1] Source One" not in body_before_sources
    assert "## Sources" in report


def test_search_web_falls_back_across_backends(monkeypatch):
    calls = []

    class DummyDDGS:
        def __init__(self, timeout=15):
            self.timeout = timeout

        def text(self, query, max_results=5, backend=None):
            calls.append(backend)
            if backend == "yahoo,wikipedia,startpage":
                return []
            return [
                {
                    "title": "Fallback Result",
                    "href": "https://example.org/fallback",
                    "body": "Fallback snippet content.",
                }
            ]

    monkeypatch.setattr(search_mod, "DDGS", DummyDDGS)
    results = search_mod.search_web("edge inference", max_results=3)

    assert calls[0] == "yahoo,wikipedia,startpage"
    assert len(results) == 1
    assert results[0]["url"] == "https://example.org/fallback"
