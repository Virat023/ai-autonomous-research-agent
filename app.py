import os
import re

import streamlit as st

from research_agent.research import research_topic


st.set_page_config(page_title="AI Autonomous Research Agent", layout="centered")
st.title("AI Autonomous Research & Analyst Agent")
st.caption("Local-first multi-step web research powered by Ollama and ddgs.")

topic = st.text_input("Research Topic", placeholder="e.g., quantum computing")

col1, col2 = st.columns(2)
with col1:
    max_results = st.slider("Max unique-domain sources", min_value=1, max_value=10, value=5)
with col2:
    model = st.text_input("Ollama Model", value="qwen3:1.7b")

verify = st.checkbox("Run extra LLM claim verification (--verify)", value=False)

if st.button("Run Research", type="primary"):
    if not topic.strip():
        st.error("Please enter a research topic.")
    else:
        os.environ["RESEARCH_AGENT_SEARCH_MAX_RESULTS"] = str(max_results)
        os.environ["RESEARCH_AGENT_MODEL"] = model.strip() or "qwen3:1.7b"

        with st.spinner("Planning queries, fetching sources, and synthesizing report..."):
            try:
                report = research_topic(topic, verify=verify)
            except (ValueError, RuntimeError) as error:
                st.error(f"Research failed: {error}")
            else:
                st.markdown(report)
                slug = re.sub(r"[^a-z0-9]+", "-", topic.strip().lower()).strip("-") or "research"
                st.download_button(
                    label="Download Markdown Report",
                    data=report,
                    file_name=f"{slug}-report.md",
                    mime="text/markdown",
                )
