"""Metrics and auditable brand/competitor evidence extraction."""
from __future__ import annotations
import re
from collections import Counter
from source_classifier import normalize_domain

def _aliases(entity: dict) -> list[str]:
    return [entity.get("name", ""), *entity.get("aliases", [])]

def mentions(text: str, entity: dict) -> bool:
    haystack = (text or "").casefold()
    for alias in _aliases(entity):
        if alias and re.search(r"(?<!\w)" + re.escape(alias.casefold()) + r"(?!\w)", haystack):
            return True
    return False

def explicit_recommendation(text: str, entity: dict) -> bool:
    patterns = (r"recommend(?:ed|s|ing)?", r"top pick", r"best choice", r"consider (?:buying|trying)")
    for sentence in re.split(r"(?<=[.!?])\s+", text or ""):
        if not mentions(sentence, entity): continue
        if any(re.search(p, sentence, re.I) for p in patterns): return True
    return False

def health_claim_flags(text: str) -> list[str]:
    """Flag language for human review; these matches do not establish claim validity."""
    checks={"treatment/cure language":r"\b(cure[sd]?|treat(?:s|ed|ment)?|diagnos(?:e|is|ed)|prevent(?:s|ed|ion)?)\b",
            "clinical efficacy language":r"\b(clinically proven|proven to|clinical efficacy|cures?\s+\w+)\b",
            "absolute health promise":r"\b(guaranteed results|works for everyone|no side effects)\b"}
    return [label for label,pattern in checks.items() if re.search(pattern,text or "",re.I)]

def metrics(results: list[dict], brand: dict, competitors: list[dict]) -> dict:
    successful = [r for r in results if r.get("status") == "success"]
    n = len(successful)
    def rate(count): return {"count": count, "denominator": n, "percent": round(count * 100 / n, 1) if n else None}
    brand_mentions = sum(bool(r.get("brand_mentioned")) for r in successful)
    brand_citations = sum(bool(r.get("brand_cited")) for r in successful)
    brand_recs = sum(bool(r.get("brand_recommended")) for r in successful)
    comp = {}
    for c in competitors:
        name = c["name"]
        rows = [r for r in successful if name in r.get("competitors_mentioned", []) or name in r.get("competitors_cited", [])]
        cited = sum(name in r.get("competitors_cited", []) for r in successful)
        mentioned = sum(name in r.get("competitors_mentioned", []) for r in successful)
        rec = sum(name in r.get("competitors_recommended", []) for r in successful)
        comp[name] = {"mention": rate(mentioned), "citation": rate(cited), "recommendation": rate(rec)}
    domains = Counter(d for r in successful for d in set(r.get("cited_domains", [])))
    gaps = sum(bool(r.get("competitors_cited")) and not r.get("brand_cited") for r in successful)
    return {"successful": n, "attempted": len(results), "failed": len(results)-n,
            "brand_mention": rate(brand_mentions), "brand_citation": rate(brand_citations),
            "brand_recommendation": rate(brand_recs), "competitors": comp,
            "third_party_domains": dict(domains), "citation_gap": {"count": gaps, "denominator": n}}

def enrich_result(answer: str, citations: list[dict], brand: dict, competitors: list[dict]) -> dict:
    domains = sorted({normalize_domain(c.get("url", "")) for c in citations if c.get("url")})
    b_domains = [normalize_domain(d) for d in brand.get("domains", [])]
    comp_mentions = [c["name"] for c in competitors if mentions(answer, c)]
    comp_cited = [c["name"] for c in competitors if any(any(normalize_domain(d) == normalize_domain(x) or normalize_domain(d).endswith("." + normalize_domain(x)) for x in c.get("domains", [])) for d in domains)]
    return {"brand_mentioned": mentions(answer, brand),
            "brand_recommended": explicit_recommendation(answer, brand),
            "health_claim_flags": health_claim_flags(answer),
            "brand_cited": any(any(d == bd or d.endswith("." + bd) for bd in b_domains) for d in domains),
            "competitors_mentioned": comp_mentions,
            "competitors_recommended": [c["name"] for c in competitors if explicit_recommendation(answer, c)],
            "competitors_cited": comp_cited, "cited_domains": domains}
