"""Transparent, editable rules for classifying cited domains."""
from urllib.parse import urlparse

DEFAULT_CATEGORIES = {
    "ritual.com": "brand_owned",
    "humnutrition.com": "competitor",
    "thorne.com": "competitor",
    "naturemade.com": "competitor",
    "perelelhealth.com": "competitor",
}

def normalize_domain(value: str) -> str:
    value = (value or "").strip().lower()
    if not value:
        return ""
    parsed = urlparse(value if "://" in value else "//" + value)
    host = (parsed.hostname or "").removeprefix("www.").rstrip(".")
    return host

def classify_domain(domain: str, mappings: dict[str, str] | None = None) -> str:
    host = normalize_domain(domain)
    rules = {**DEFAULT_CATEGORIES, **(mappings or {})}
    for known, category in rules.items():
        known = normalize_domain(known)
        if host == known or host.endswith("." + known):
            return category
    # Transparent heuristics are deliberately conservative; uncertain domains remain unknown.
    if any(x in host for x in ("reddit.", "quora.", "forum.")):
        return "forum_community"
    if any(x in host for x in ("amazon.", "trustpilot.", "yelp.")):
        return "review_platform"
    return "unknown_needs_review"
