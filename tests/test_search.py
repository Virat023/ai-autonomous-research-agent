import pytest

from research_agent import search


def test_search_web_returns_title_url_and_snippet(monkeypatch):
    class FakeDDGS:
        def text(self, query, max_results):
            assert query == "climate change"
            assert max_results == 2
            return [
                {
                    "title": "Example source",
                    "href": "https://example.com",
                    "body": "A short description.",
                }
            ]

    monkeypatch.setattr(search, "DDGS", lambda: FakeDDGS())

    results = search.search_web("  climate change  ", max_results=2)

    assert results == [
        {
            "title": "Example source",
            "url": "https://example.com",
            "snippet": "A short description.",
        }
    ]


def test_search_web_replaces_long_title_with_domain_and_deduplicates(monkeypatch):
    url = "https://www.example.com/article"

    class FakeDDGS:
        def text(self, query, max_results):
            return [
                {
                    "title": "A concatenated title " * 10,
                    "href": url,
                    "body": "A description.",
                },
                {
                    "title": "Duplicate result",
                    "href": url,
                    "body": "Duplicate description.",
                },
            ]

    monkeypatch.setattr(search, "DDGS", lambda: FakeDDGS())

    results = search.search_web("example topic")

    assert results == [
        {
            "title": "example.com",
            "url": url,
            "snippet": "A description.",
        }
    ]


def test_search_web_rejects_blank_query():
    with pytest.raises(ValueError, match="Search query cannot be blank."):
        search.search_web("   ")

def test_search_web_skips_relative_and_invalid_urls(monkeypatch):
    class FakeDDGS:
        def text(self, query, max_results):
            return [
                {
                    "title": "Relative proxy link",
                    "href": "/go/v1/AR0zLTUHbq2hax2EXAEo",
                    "body": "Broken relative link.",
                },
                {
                    "title": "Valid source",
                    "href": "https://example.com/nlp",
                    "body": "Valid description.",
                },
            ]

    monkeypatch.setattr(search, "DDGS", lambda: FakeDDGS())

    results = search.search_web("natural language processing")

    assert results == [
        {
            "title": "Valid source",
            "url": "https://example.com/nlp",
            "snippet": "Valid description.",
        }
    ]


def test_search_web_deduplicates_by_domain_and_filters_unverified(monkeypatch):
    class FakeDDGS:
        def text(self, query, max_results):
            return [
                {
                    "title": "Blocked wiki",
                    "href": "https://grokipedia.com/page/NLP",
                    "body": "Skip this.",
                },
                {
                    "title": "Ad link",
                    "href": "https://www.bing.com/aclick?u=abc",
                    "body": "Skip ad.",
                },
                {
                    "title": "GFG Intro",
                    "href": "https://www.geeksforgeeks.org/nlp/intro/",
                    "body": "First GFG page.",
                },
                {
                    "title": "GFG Tutorial",
                    "href": "https://geeksforgeeks.org/nlp/tutorial/",
                    "body": "Second GFG page.",
                },
                {
                    "title": "IBM NLP",
                    "href": "https://www.ibm.com/think/topics/nlp",
                    "body": "IBM overview.",
                },
            ]

    monkeypatch.setattr(search, "DDGS", lambda: FakeDDGS())

    results = search.search_web("nlp")

    assert results == [
        {
            "title": "GFG Intro",
            "url": "https://www.geeksforgeeks.org/nlp/intro/",
            "snippet": "First GFG page.",
        },
        {
            "title": "IBM NLP",
            "url": "https://www.ibm.com/think/topics/nlp",
            "snippet": "IBM overview.",
        },
    ]
