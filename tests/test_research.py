import pytest
from research_agent import research

def test_research_topic_builds_report_with_source_citations(monkeypatch):
    captured = {}

    monkeypatch.setattr(
        research,
        "search_web",
        lambda query, max_results: [
            {
                "title": "Climate overview",
                "url": "https://example.com/climate",
                "snippet": "A short climate summary.",
            }
        ],
    )
    monkeypatch.setattr(
        research,
        "extract_page_text",
        lambda url: "Average temperatures are rising.",
    )

    def fake_generate_response(prompt):
        captured["prompt"] = prompt
        return (
            "## Summary\nAverage temperatures are rising [1].\n\n"
            "## Key findings\n- Average temperatures are rising [1].\n\n"
            "## Conclusion\nThe source reports rising average temperatures [1]."
        )

    monkeypatch.setattr(research, "generate_response", fake_generate_response)

    report = research.research_topic("  climate change  ")

    assert "Average temperatures are rising [1]." in report
    assert "[1] Climate overview - https://example.com/climate" in report
    assert "Average temperatures are rising." in captured["prompt"]
    assert "climate change" in captured["prompt"]

def test_research_topic_skips_empty_sources_from_limitations(monkeypatch):
    monkeypatch.setattr(
        research,
        "search_web",
        lambda query, max_results: [
            {
                "title": "Empty source",
                "url": "https://example.com/empty",
                "snippet": "",
            },
            {
                "title": "Climate overview",
                "url": "https://example.com/climate",
                "snippet": "A short climate summary.",
            },
        ],
    )
    monkeypatch.setattr(research, "extract_page_text", lambda url: "")
    monkeypatch.setattr(
        research,
        "generate_response",
        lambda prompt: (
            "## Summary\nA short climate summary [1].\n\n"
            "## Key findings\n- A short climate summary [1].\n\n"
            "## Conclusion\nThe snippet summarizes climate [1]."
        ),
    )

    report = research.research_topic("climate change")

    assert "Empty source" not in report
    assert "search snippets were used instead: Climate overview." in report
def test_research_topic_raises_when_search_returns_no_results(monkeypatch):
    monkeypatch.setattr(research, "search_web", lambda query, max_results: [])

    with pytest.raises(RuntimeError, match="No search results found."):
        research.research_topic("solar energy")


def test_research_topic_raises_when_no_usable_source_content(monkeypatch):
    monkeypatch.setattr(
        research,
        "search_web",
        lambda query, max_results: [
            {
                "title": "Blocked source",
                "url": "https://example.com/blocked",
                "snippet": "",
            }
        ],
    )

    def failing_extract(url):
        raise RuntimeError("403 Forbidden")

    monkeypatch.setattr(research, "extract_page_text", failing_extract)

    with pytest.raises(RuntimeError, match="No usable source content found."):
        research.research_topic("solar energy")    