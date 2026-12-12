import argparse
import re
import time
from urllib.parse import urlsplit

from research_agent.research import research_topic


DEFAULT_EVAL_TOPICS = [
    "solar energy",
    "quantum computing",
    "electric vehicle battery recycling",
]


def _extract_metrics(report: str) -> dict[str, int | bool]:
    body, _, sources_section = report.partition("## Sources")
    cited_numbers = set(re.findall(r"\[(\d+)\]", body))
    source_urls = re.findall(r"^\[\d+\]\s+.+?\s+-\s+(https?://\S+)$", sources_section, re.MULTILINE)
    domains = {
        urlsplit(url).netloc.removeprefix("www.").lower()
        for url in source_urls
    }
    return {
        "sources": len(source_urls),
        "cited_sources": len(cited_numbers),
        "unique_domains": len(domains),
        "low_overlap": "Some cited claims had low keyword overlap" in report,
    }


def evaluate_topics(topics: list[str]) -> list[dict[str, object]]:
    """Run research_topic on each topic and collect latency and quality metrics."""
    rows = []
    for topic in topics:
        started = time.perf_counter()
        try:
            report = research_topic(topic)
            metrics = _extract_metrics(report)
            rows.append(
                {
                    "topic": topic,
                    "status": "ok",
                    "duration_s": round(time.perf_counter() - started, 1),
                    **metrics,
                }
            )
        except Exception as error:
            rows.append(
                {
                    "topic": topic,
                    "status": f"error: {error}",
                    "duration_s": round(time.perf_counter() - started, 1),
                    "sources": 0,
                    "cited_sources": 0,
                    "unique_domains": 0,
                    "low_overlap": False,
                }
            )
    return rows


def format_eval_table(rows: list[dict[str, object]]) -> str:
    """Format evaluation metrics as a Markdown table."""
    lines = [
        "| Topic | Status | Time (s) | Sources | Cited | Unique Domains | Low Overlap |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | :--- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['topic']} | {row['status']} | {row['duration_s']} | "
            f"{row['sources']} | {row['cited_sources']} | {row['unique_domains']} | "
            f"{'yes' if row['low_overlap'] else 'no'} |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate research-agent across topics.")
    parser.add_argument(
        "topics",
        nargs="*",
        default=DEFAULT_EVAL_TOPICS,
        help="Topics to evaluate (defaults to built-in benchmark topics).",
    )
    args = parser.parse_args(argv)
    rows = evaluate_topics(args.topics)
    print(format_eval_table(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
