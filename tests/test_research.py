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
                "url": "https://second.example.com/climate",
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
    assert "[1] Climate overview - https://second.example.com/climate" in report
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
                "url": "https://second.example.com/climate",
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
    monkeypatch.setattr(research, "plan_subqueries", lambda topic: [topic])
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

    monkeypatch.setattr(research, "plan_subqueries", lambda topic: [topic])
    monkeypatch.setattr(research, "extract_page_text", failing_extract)

    with pytest.raises(RuntimeError, match="No usable source content found."):
        research.research_topic("solar energy")    

def test_research_topic_plans_subqueries_and_merges_unique_domains(monkeypatch):
    seen_queries = []

    def fake_search(query, max_results):
        seen_queries.append(query)
        if query == "battery recycling":
            return [
                {
                    "title": "Overview",
                    "url": "https://example.org/overview",
                    "snippet": "Battery recycling recovers lithium.",
                }
            ]
        return [
            {
                "title": "Duplicate domain",
                "url": "https://www.example.org/dup",
                "snippet": "Should be skipped.",
            },
            {
                "title": "Challenges",
                "url": "https://second.org/challenges",
                "snippet": "Hydrometallurgical recovery faces cost challenges.",
            },
        ]

    def fake_generate(prompt):
        if "short, distinct web search queries" in prompt:
            return "1. battery recycling challenges\n2. battery recycling applications"
        return (
            "## Summary\nBattery recycling recovers lithium [1].\n\n"
            "## Key findings\n- Hydrometallurgical recovery faces cost challenges [2].\n\n"
            "## Conclusion\nBattery recycling recovers materials despite cost challenges [1][2]."
        )

    monkeypatch.setattr(research, "search_web", fake_search)
    monkeypatch.setattr(research, "extract_page_text", lambda url: "")
    monkeypatch.setattr(research, "generate_response", fake_generate)

    report = research.research_topic("battery recycling")

    assert seen_queries == [
        "battery recycling",
        "battery recycling challenges",
        "battery recycling applications",
    ]
    assert "[1] Overview - https://example.org/overview" in report
    assert "[2] Challenges - https://second.org/challenges" in report
    assert "Duplicate domain" not in report


def test_select_relevant_excerpts_surfaces_deep_relevant_passages():
    filler = "Official banner notice for navigation and site policy details. " * 20
    relevant = "Lithium-ion battery recycling recovers cobalt, nickel, and lithium through hydrometallurgical processing."
    long_text = f"{filler}{relevant} {filler}"

    excerpt = research.select_relevant_excerpts(
        long_text,
        ["battery recycling", "lithium cobalt recovery"],
        max_chars=400,
        chunk_size=180,
    )

    assert "hydrometallurgical processing" in excerpt
    assert len(excerpt) <= 400
