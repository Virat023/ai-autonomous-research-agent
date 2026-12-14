from urllib.parse import urlsplit

from ddgs import DDGS


_BLOCKED_DOMAINS = ("grokipedia.com",)


def _normalize_domain(netloc: str) -> str:
    return netloc.removeprefix("www.").lower()


def _is_unverified_url(url: str, domain: str) -> bool:
    lowered = url.lower()
    return any(blocked in domain for blocked in _BLOCKED_DOMAINS) or "bing.com/aclick" in lowered


def search_web(query: str, max_results: int = 5) -> list[dict[str, str]]:
    """Search the web and return cleaned, domain-diverse titles, URLs, and descriptions."""
    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValueError("Search query cannot be blank.")

    cleaned_results = []
    seen_domains = set()

    for backend_name in ("yahoo,wikipedia,startpage", "yahoo", "auto"):
        try:
            fetched = DDGS(timeout=15).text(
                cleaned_query,
                max_results=max_results,
                backend=backend_name,
            )
            results = list(fetched) if fetched else []
        except TypeError:
            results = list(DDGS().text(cleaned_query, max_results=max_results))
        except Exception:
            results = []

        for result in results:
            url = str(result.get("href") or "").strip()
            parsed = urlsplit(url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                continue

            domain = _normalize_domain(parsed.netloc)
            if _is_unverified_url(url, domain) or domain in seen_domains:
                continue
            seen_domains.add(domain)

            title = " ".join(str(result.get("title") or "").split())
            if not title or len(title) > 120:
                title = domain or url

            snippet = " ".join(str(result.get("body") or "").split())

            cleaned_results.append(
                {
                    "title": title,
                    "url": url,
                    "snippet": snippet,
                }
            )

        if cleaned_results:
            break

    return cleaned_results
