"""URL normalization helpers for SERP matching and crawl deduplication."""

from __future__ import annotations

from urllib.parse import urlparse, urlunparse

_TRACKING_PARAMS = frozenset(
    {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "gclid",
        "fbclid",
    }
)


def normalize_url(url: str) -> str:
    """Normalize URL for comparison (scheme, host, path; strip trailing slash)."""
    text = url.strip()
    if not text:
        return ""
    if not text.startswith(("http://", "https://")):
        text = f"https://{text}"

    parsed = urlparse(text)
    scheme = parsed.scheme.lower() or "https"
    netloc = parsed.netloc.lower()
    if not netloc and parsed.path:
        # urlparse puts "example.com" in path when scheme missing
        reparsed = urlparse(f"https://{text}")
        netloc = reparsed.netloc.lower()
        path = reparsed.path.rstrip("/") or ""
    else:
        path = parsed.path.rstrip("/") or ""

    return urlunparse((scheme, netloc, path, "", "", ""))


def extract_domain(url: str) -> str:
    normalized = normalize_url(url)
    if not normalized:
        return ""
    host = urlparse(normalized).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def urls_match(a: str, b: str) -> bool:
    return normalize_url(a) == normalize_url(b)


def is_valid_http_url(url: str) -> bool:
    """Return True when URL has a plausible http(s) host."""
    normalized = normalize_url(url)
    if not normalized:
        return False
    parsed = urlparse(normalized)
    if parsed.scheme not in {"http", "https"}:
        return False
    host = parsed.netloc.lower()
    if not host or "." not in host:
        return False
    return True
