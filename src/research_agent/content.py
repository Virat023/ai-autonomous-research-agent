import re

import httpx
from bs4 import BeautifulSoup

from research_agent.settings import load_settings


DEFAULT_HEADERS = {
    "User-Agent": (
        "ai-autonomous-research-agent/0.1 "
        "(https://github.com/Virat023/ai-autonomous-research-agent)"
    ),
}


def extract_page_text(url: str) -> str:
    """Download a web page and return its readable text."""
    timeout = load_settings().page_fetch_timeout_seconds
    response = httpx.get(
        url,
        timeout=timeout,
        follow_redirects=True,
        headers=DEFAULT_HEADERS,
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    for element in soup(
        ["script", "style", "nav", "footer", "header", "noscript", "aside", "form"]
    ):
        element.decompose()

    target = soup.find("article") or soup.find("main") or soup.body or soup
    paragraphs = [p.get_text(" ", strip=True) for p in target.find_all("p")]
    paragraph_text = " ".join(text for text in paragraphs if text)
    if len(paragraph_text) >= 150:
        blocks = [
            el.get_text(" ", strip=True)
            for el in target.find_all(["h1", "h2", "h3", "p"])
        ]
        raw_text = " ".join(block for block in blocks if block)
    else:
        raw_text = target.get_text(" ", strip=True)

    return re.sub(r"\s*\[\d+\]", "", raw_text)
