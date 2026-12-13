from research_agent import cli


def test_main_prompts_for_topic_and_saves_report(monkeypatch, capsys, tmp_path):
    report = "# Research Report: climate change\n\nA finding [1]."

    monkeypatch.setattr(cli, "configure_logging", lambda: None)
    monkeypatch.setattr("builtins.input", lambda _: "  climate change  ")
    monkeypatch.setattr(cli, "research_topic", lambda topic: report)
    monkeypatch.setattr(cli, "REPORTS_DIR", tmp_path)
    monkeypatch.delenv("RESEARCH_AGENT_MODEL", raising=False)

    cli.main([])

    output = capsys.readouterr().out
    assert report in output
    assert "Saved report:" in output

    saved_reports = list(tmp_path.glob("climate-change-*.md"))
    assert len(saved_reports) == 1
    assert saved_reports[0].read_text(encoding="utf-8") == report


def test_main_uses_topic_argument_and_saves_report(monkeypatch, capsys, tmp_path):
    report = "# Research Report: solar energy\n\nA finding [1]."
    captured = {}

    def fake_research_topic(topic):
        captured["topic"] = topic
        return report

    monkeypatch.setattr(cli, "configure_logging", lambda: None)
    monkeypatch.setattr(cli, "research_topic", fake_research_topic)
    monkeypatch.setattr(cli, "REPORTS_DIR", tmp_path)
    monkeypatch.delenv("RESEARCH_AGENT_MODEL", raising=False)

    cli.main(["solar", "energy"])

    output = capsys.readouterr().out
    assert captured["topic"] == "solar energy"
    assert report in output
    assert "Enter a research topic:" not in output

    saved_reports = list(tmp_path.glob("solar-energy-*.md"))
    assert len(saved_reports) == 1
    assert saved_reports[0].read_text(encoding="utf-8") == report


def test_main_displays_error_for_blank_topic(monkeypatch, capsys):
    monkeypatch.setattr(cli, "configure_logging", lambda: None)
    monkeypatch.setattr("builtins.input", lambda _: "   ")

    cli.main([])

    assert capsys.readouterr().out.strip() == "Error: Topic cannot be blank."

def test_main_supports_max_results_and_output_flags(monkeypatch, capsys, tmp_path):
    report = "# Research Report: solar energy\n\nA finding [1]."
    output_file = tmp_path / "custom" / "solar.md"

    monkeypatch.setattr(cli, "configure_logging", lambda: None)
    monkeypatch.setattr(cli, "research_topic", lambda topic: report)

    cli.main(["--max-results", "3", "--output", str(output_file), "solar", "energy"])

    assert output_file.read_text(encoding="utf-8") == report
    assert f"Saved report: {output_file}" in capsys.readouterr().out


def test_main_sets_model_env_var(monkeypatch, tmp_path):
    report = "# Research Report: solar energy\n\nA finding [1]."
    monkeypatch.setattr(cli, "configure_logging", lambda: None)
    monkeypatch.setattr(cli, "research_topic", lambda topic: report)
    monkeypatch.setattr(cli, "REPORTS_DIR", tmp_path)
    monkeypatch.delenv("RESEARCH_AGENT_MODEL", raising=False)

    cli.main(["--model", "qwen3:4b", "solar", "energy"])

    import os
    assert os.environ["RESEARCH_AGENT_MODEL"] == "qwen3:4b"


def test_main_passes_verify_flag(monkeypatch, tmp_path):
    captured = {}

    def fake_research(topic, verify=False):
        captured["verify"] = verify
        return "# Research Report: solar energy\n\nA finding [1]."

    monkeypatch.setattr(cli, "configure_logging", lambda: None)
    monkeypatch.setattr(cli, "research_topic", fake_research)
    monkeypatch.setattr(cli, "REPORTS_DIR", tmp_path)

    cli.main(["--verify", "solar", "energy"])

    assert captured["verify"] is True
