import pytest

from research_agent import research


def test_research_topic_rejects_uncited_model_findings(monkeypatch):
    monkeypatch.setattr(
        research,
        "search_web",
        lambda query, max_results: [
            {
                "title": "Solar overview",
                "url": "https://example.com/solar",
                "snippet": "Solar panels convert sunlight to electricity.",
            }
        ],
    )
    monkeypatch.setattr(
        research,
        "extract_page_text",
        lambda url: "Solar panels convert sunlight to electricity.",
    )
    monkeypatch.setattr(
        research,
        "generate_response",
        lambda prompt: (
            "## Summary\nSolar panels make electricity.\n\n"
            "## Key findings\n- Solar panels make electricity.\n\n"
            "## Conclusion\nSolar panels make electricity."
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="did not include source citations",
    ):
        research.research_topic("solar panels")

def test_research_topic_flags_citation_with_no_source_overlap(monkeypatch):
    monkeypatch.setattr(
        research,
        "search_web",
        lambda query, max_results: [
            {
                "title": "Solar overview",
                "url": "https://example.com/solar",
                "snippet": "Solar panels convert sunlight to electricity.",
            }
        ],
    )
    monkeypatch.setattr(
        research,
        "extract_page_text",
        lambda url: "Solar panels convert sunlight to electricity.",
    )
    monkeypatch.setattr(
        research,
        "generate_response",
        lambda prompt: (
            "## Summary\nSolar panels convert sunlight to electricity [1].\n\n"
            "## Key findings\n- Green roofs reduce urban heat islands [1].\n\n"
            "## Conclusion\nSolar panels generate electricity [1]."
        ),
    )

    report = research.research_topic("solar panels")

    assert "Some cited claims had low keyword overlap" in report
    assert "Green roofs reduce urban heat islands" in report


def test_research_topic_verify_flags_unsupported_claims(monkeypatch):
    monkeypatch.setattr(research, "plan_subqueries", lambda topic: [topic])
    monkeypatch.setattr(
        research,
        "search_web",
        lambda query, max_results: [
            {
                "title": "Solar overview",
                "url": "https://example.com/solar",
                "snippet": "Solar panels convert sunlight to electricity.",
            }
        ],
    )
    monkeypatch.setattr(
        research,
        "extract_page_text",
        lambda url: "Solar panels convert sunlight to electricity.",
    )

    def fake_generate(prompt):
        if "Review the draft report against the supplied sources" in prompt:
            return "- Claimed 99% efficiency is not supported by the source."
        return (
            "## Summary\nSolar panels achieve 99% efficiency [1].\n\n"
            "## Key findings\n- Solar panels convert sunlight to electricity [1].\n\n"
            "## Conclusion\nSolar panels generate electricity [1]."
        )

    monkeypatch.setattr(research, "generate_response", fake_generate)

    report = research.research_topic("solar panels", verify=True)

    assert "LLM verification flagged potentially unsupported claims" in report
    assert "Claimed 99% efficiency is not supported by the source." in report


def test_research_topic_strips_out_of_range_citations_when_valid_ones_exist(monkeypatch):
    monkeypatch.setattr(research, "plan_subqueries", lambda topic: [topic])
    monkeypatch.setattr(
        research,
        "search_web",
        lambda query, max_results: [
            {
                "title": "Book history",
                "url": "https://example.com/books",
                "snippet": "Books record and share human knowledge.",
            }
        ],
    )
    monkeypatch.setattr(
        research,
        "extract_page_text",
        lambda url: "Books record and share human knowledge.",
    )
    monkeypatch.setattr(
        research,
        "generate_response",
        lambda prompt: (
            "## Summary\nBooks record and share human knowledge [1][4].\n\n"
            "## Key findings\n- Books preserve knowledge across generations [1].\n\n"
            "## Conclusion\nBooks remain vital for sharing knowledge [1]."
        ),
    )

    report = research.research_topic("books")

    assert "[4]" not in report
    assert "[1]" in report
