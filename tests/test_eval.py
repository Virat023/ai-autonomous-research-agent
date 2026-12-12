from research_agent import eval as research_eval


def test_evaluate_topics_collects_metrics_and_handles_errors(monkeypatch):
    def fake_research(topic):
        if topic == "failing topic":
            raise RuntimeError("No search results found.")
        return (
            "# Research Report: solar energy\n\n"
            "## Summary\nSolar energy comes from the sun [1].\n\n"
            "## Key findings\n- Panels generate electricity [2].\n\n"
            "## Conclusion\nSolar power is renewable [1][2].\n\n"
            "## Sources\n\n"
            "[1] Wiki - https://en.wikipedia.org/wiki/Solar_energy\n"
            "[2] DOE - https://www.energy.gov/topics/solar-energy"
        )

    monkeypatch.setattr(research_eval, "research_topic", fake_research)

    rows = research_eval.evaluate_topics(["solar energy", "failing topic"])

    assert rows[0]["status"] == "ok"
    assert rows[0]["sources"] == 2
    assert rows[0]["cited_sources"] == 2
    assert rows[0]["unique_domains"] == 2
    assert rows[0]["low_overlap"] is False

    assert rows[1]["status"] == "error: No search results found."
    assert rows[1]["sources"] == 0

    table = research_eval.format_eval_table(rows)
    assert "| solar energy | ok |" in table
    assert "| failing topic | error: No search results found. |" in table
