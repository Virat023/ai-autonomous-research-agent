import logging
import os
import re

import streamlit as st

from research_agent.research import research_topic


logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Research Desk",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(ellipse at 15% 0%, rgba(27, 78, 100, 0.22), transparent 38%),
            linear-gradient(180deg, #0b1020 0%, #101827 55%, #0b1020 100%);
    }

    [data-testid="stHeader"] {
        background: rgba(11, 16, 32, 0.75);
    }

    .block-container {
        max-width: 1220px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    [data-testid="stSidebar"] {
        background: #101827;
        border-right: 1px solid rgba(148, 163, 184, 0.16);
    }

    .eyebrow {
        color: #5eead4;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        margin-bottom: 0.4rem;
    }

    .hero-copy {
        color: #a9b7ca;
        font-size: 1.05rem;
        max-width: 760px;
        margin-top: -0.3rem;
        margin-bottom: 1.4rem;
    }

    [data-testid="stMetric"] {
        background: rgba(20, 31, 49, 0.82);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
        padding: 0.9rem 1rem;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: rgba(148, 163, 184, 0.18);
        border-radius: 16px;
    }

    .empty-state {
        background: rgba(20, 31, 49, 0.72);
        border: 1px dashed rgba(148, 163, 184, 0.32);
        border-radius: 16px;
        padding: 1.4rem;
        color: #cbd5e1;
        margin-top: 1rem;
    }

    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button[kind="primary"] {
        border-radius: 10px;
        font-weight: 700;
        min-height: 2.8rem;
    }

    a {
        color: #5eead4 !important;
        text-decoration: underline;
        text-underline-offset: 0.15em;
    }

    a:focus-visible,
    button:focus-visible,
    input:focus-visible {
        outline: 3px solid #5eead4 !important;
        outline-offset: 3px !important;
    }

    @media (max-width: 700px) {
        .block-container {
            padding-top: 1rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_section(markdown: str, heading: str) -> str:
    """Return the text below a level-two Markdown heading."""
    pattern = rf"(?ms)^##\s+{re.escape(heading)}[ \t]*\n(.*?)(?=^##\s+|\Z)"
    match = re.search(pattern, markdown)
    return match.group(1).strip() if match else ""


def parse_sources(markdown: str) -> list[tuple[str, str, str]]:
    """Read numbered source entries from the report's Sources section."""
    pattern = re.compile(
        r"(?m)^\[(\d+)\]\s+(.+?)\s+[-—]\s+(https?://\S+)\s*$"
    )
    return [
        (number, title.strip(), url.strip())
        for number, title, url in pattern.findall(markdown)
    ]


def linkify_citations(
    markdown: str,
    sources: list[tuple[str, str, str]],
) -> str:
    """Turn report citation markers into links to their matching sources."""
    source_urls = {number: url for number, _title, url in sources}

    def replace_citation(match: re.Match[str]) -> str:
        number = match.group(1)
        url = source_urls.get(number)
        if not url:
            return match.group(0)
        return f"[{number}]({url})"

    return re.sub(r"(?<!\!)\[(\d+)\](?!\()", replace_citation, markdown)


for key, default in (
    ("research_report", ""),
    ("research_error", ""),
    ("research_topic", ""),
    ("research_model", ""),
):
    if key not in st.session_state:
        st.session_state[key] = default


with st.sidebar:
    st.markdown("### ⚙️ Research settings")
    st.caption("Choose how the research run should work.")

    max_results = st.slider(
        "Maximum unique-domain sources",
        min_value=1,
        max_value=10,
        value=5,
        help="The agent will try to gather sources from different domains.",
    )

    model = st.text_input(
        "Ollama model",
        value="qwen3:1.7b",
        help="Use a model already installed in Ollama.",
    )

    verify = st.checkbox(
        "Run an extra model-assisted claim check",
        value=False,
        help="This check can help spot issues, but it can also miss errors.",
    )

    st.divider()
    st.caption("Ollama runs locally. Web searches still use online search services.")


st.markdown(
    '<div class="eyebrow">Local research workspace</div>',
    unsafe_allow_html=True,
)
st.title("Research Desk")
st.markdown(
    '<div class="hero-copy">'
    "Turn a research question into a structured report with linked sources."
    "</div>",
    unsafe_allow_html=True,
)


with st.container(border=True):
    st.markdown("### Start a research run")
    st.caption(
        "Enter a focused question. You can change the model and source limit "
        "in the sidebar."
    )

    with st.form("research_form"):
        topic = st.text_input(
            "Research question",
            placeholder=(
                "For example: How are grid-scale batteries used with solar power?"
            ),
        )
        submitted = st.form_submit_button(
            "Run research",
            type="primary",
            use_container_width=True,
        )


if submitted:
    if not topic.strip():
        st.session_state.research_error = "Please enter a research question."
        st.session_state.research_report = ""
    else:
        st.session_state.research_error = ""
        st.session_state.research_report = ""

        selected_model = model.strip() or "qwen3:1.7b"
        os.environ["RESEARCH_AGENT_SEARCH_MAX_RESULTS"] = str(max_results)
        os.environ["RESEARCH_AGENT_MODEL"] = selected_model

        with st.spinner("Searching sources and preparing your report…"):
            try:
                report = research_topic(topic.strip(), verify=verify)
            except Exception as error:
                logger.exception("Research run failed")
                st.session_state.research_error = str(error)
            else:
                st.session_state.research_report = report
                st.session_state.research_topic = topic.strip()
                st.session_state.research_model = selected_model


if st.session_state.research_error:
    st.error(f"Research failed: {st.session_state.research_error}")


report = st.session_state.research_report

if not report:
    st.markdown(
        """
        <div class="empty-state">
            <strong>Your research report will appear here.</strong><br>
            Start with a focused question. The agent will gather sources,
            draft a report, and list any retrieval limitations.
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    verification_marker = "LLM verification flagged potentially unsupported claims:"
    report_without_checks, marker, verification_notes = report.partition(
        verification_marker
    )

    title_match = re.search(r"(?m)^#\s+(.+)$", report_without_checks)
    report_title = title_match.group(1).strip() if title_match else "Research report"

    summary = get_section(report_without_checks, "Summary")
    findings = get_section(report_without_checks, "Key findings")
    conclusion = get_section(report_without_checks, "Conclusion")
    source_markdown = get_section(report_without_checks, "Sources")
    limitations = get_section(report_without_checks, "Limitations")
    sources = parse_sources(source_markdown)

    main_sections = []
    for heading, content in (
        ("Summary", summary),
        ("Key findings", findings),
        ("Conclusion", conclusion),
    ):
        if content:
            linked_content = linkify_citations(content, sources)
            main_sections.append(f"## {heading}\n\n{linked_content}")

    citation_markers = set(
        re.findall(r"\[(\d+)\]", "\n".join(main_sections))
    )

    st.markdown("---")
    heading_col, download_col = st.columns([4, 1])

    with heading_col:
        st.markdown(f"### {report_title}")
        st.caption(
            f"Question: {st.session_state.research_topic} · "
            f"Model: {st.session_state.research_model}"
        )

    with download_col:
        slug = (
            re.sub(
                r"[^a-z0-9]+",
                "-",
                st.session_state.research_topic.lower(),
            ).strip("-")
            or "research"
        )
        st.download_button(
            "Download report",
            data=report,
            file_name=f"{slug}-report.md",
            mime="text/markdown",
            use_container_width=True,
        )

    metric_cols = st.columns(3)
    metric_cols[0].metric("Sources collected", len(sources))
    metric_cols[1].metric("Sources cited", len(citation_markers))
    metric_cols[2].metric(
        "Page text unavailable",
        "Yes" if "search snippets were used instead" in limitations.lower() else "No",
    )

    report_tab, sources_tab, checks_tab = st.tabs(
        ["Report", "Sources", "Limitations & checks"]
    )

    with report_tab:
        if main_sections:
            st.markdown("\n\n".join(main_sections))
        else:
            # Remove the report's original title so the page shows it only once.
            fallback_body = re.sub(
                r"(?m)^#\s+.+(?:\r?\n|$)",
                "",
                report_without_checks,
                count=1,
            ).strip()
            st.markdown(fallback_body or "No report text was returned.")

    with sources_tab:
        if sources:
            for number, source_title, url in sources:
                with st.container(border=True):
                    st.markdown(f"**[{number}] {source_title}**")
                    st.link_button("Open source", url)

                    if source_title.lower() in limitations.lower():
                        st.caption(
                            "Search snippet used; full page text was unavailable."
                        )
                    else:
                        st.caption("Source listed in the research report.")
        else:
            st.markdown(source_markdown or "No source list was returned.")

    with checks_tab:
        st.info(
            "Model-assisted claim checks can miss errors or approve unsupported "
            "claims. Use the source links to review important facts."
        )

        if limitations:
            st.markdown("#### Research limitations")
            st.markdown(limitations)

        if marker and verification_notes.strip():
            with st.expander("View model claim-check details"):
                st.text(verification_notes.strip())
        elif verify:
            st.caption(
                "No separate claim-check details were returned for this run."
            )
        else:
            st.caption(
                "The extra model-assisted claim check was not enabled for this run."
            )