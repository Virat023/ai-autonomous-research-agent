import argparse
import os
import re
from datetime import datetime
from pathlib import Path

from research_agent.logging_config import configure_logging
from research_agent.research import research_topic


REPORTS_DIR = Path("reports")


def save_report(topic: str, report: str, output_path: Path | None = None) -> Path:
    """Save a report to output_path or as a timestamped Markdown file in REPORTS_DIR."""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report, encoding="utf-8")
        return output_path

    topic_slug = re.sub(r"[^a-z0-9]+", "-", topic.strip().lower()).strip("-")
    topic_slug = topic_slug or "research"
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / f"{topic_slug}-{timestamp}.md"
    report_path.write_text(report, encoding="utf-8")
    return report_path


def main(argv: list[str] | None = None) -> None:
    configure_logging()

    parser = argparse.ArgumentParser(
        description="Research a topic and save a cited Markdown report."
    )
    parser.add_argument(
        "topic",
        nargs="*",
        help="Research topic. If omitted, you'll be prompted.",
    )
    parser.add_argument(
        "--max-results",
        type=int,
        default=None,
        help="Maximum number of unique-domain sources to collect.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Local Ollama model name (defaults to RESEARCH_AGENT_MODEL or qwen3:1.7b).",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run an extra LLM verification pass to check claims against sources.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional file path to save the Markdown report.",
    )
    args = parser.parse_args(argv)

    if args.max_results is not None:
        if args.max_results < 1:
            print("Error: --max-results must be at least 1.")
            return
        os.environ["RESEARCH_AGENT_SEARCH_MAX_RESULTS"] = str(args.max_results)

    if args.model is not None:
        cleaned_model = args.model.strip()
        if not cleaned_model:
            print("Error: --model cannot be blank.")
            return
        os.environ["RESEARCH_AGENT_MODEL"] = cleaned_model

    topic = " ".join(args.topic).strip()
    if not topic:
        topic = input("Enter a research topic: ")

    try:
        report = research_topic(topic, verify=True) if args.verify else research_topic(topic)
    except ValueError as error:
        print(f"Error: {error}")
        return
    except RuntimeError as error:
        print(f"Research failed: {error}")
        return

    print(report)

    try:
        report_path = save_report(topic, report, output_path=args.output)
    except OSError as error:
        print(f"Could not save report: {error}")
    else:
        print(f"\nSaved report: {report_path}")


if __name__ == "__main__":
    main()
