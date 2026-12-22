"""Evidence-linked opportunity generation. Findings are rules-based and reviewable."""
from __future__ import annotations
from collections import defaultdict, Counter
from source_classifier import classify_domain

def generate_opportunities(results: list[dict], mappings: dict | None = None) -> list[dict]:
    successful = [r for r in results if r.get("status") == "success"]
    grouped = defaultdict(list)
    for r in successful:
        if r.get("competitors_cited") and not r.get("brand_cited"):
            grouped["Citation gap: " + (r.get("topic") or "buyer topic")].append(r)
        elif r.get("brand_mentioned") and not r.get("brand_cited"):
            grouped["Mention without Ritual citation: " + (r.get("topic") or "buyer topic")].append(r)
        elif not r.get("brand_mentioned") and not r.get("brand_cited"):
            grouped["Visibility gap: " + (r.get("topic") or "buyer topic")].append(r)
    source_rows = defaultdict(list)
    for r in successful:
        for c in r.get("citations", []):
            domain = c.get("url", "").split("/")[2].removeprefix("www.") if "://" in c.get("url", "") else ""
            if domain and classify_domain(domain, mappings) not in ("brand_owned", "competitor"):
                source_rows[domain].append((r,c))
    opportunities=[]
    for title, rows in grouped.items():
        evidence=[{"prompt_id":r["prompt_id"], "excerpt":(r.get("answer") or "")[:450], "source_urls":[c["url"] for c in r.get("citations", [])]} for r in rows]
        gap = title.startswith("Citation gap")
        opportunities.append({"title":title, "observed_finding":f"Observed in {len(rows)} successful response(s); Ritual citation was absent.",
          "prompt_ids":[r["prompt_id"] for r in rows], "evidence":evidence,
          "business_relevance":"Buyer-intent visibility may affect consideration and discovery.",
          "recommended_action":"Review the cited pages and answer excerpts, then assess whether a useful, evidence-led Ritual page or update addresses the same buyer question. Validate product facts and claims before publication.",
          "priority":"High" if gap and len(rows)>=3 else "Medium", "confidence":"Medium" if len(rows)>1 else "Low",
          "priority_reason":"Raised for repeated competitor-cited gaps." if gap and len(rows)>=3 else "Set to medium because this is a limited prompt sample.",
          "confidence_reason":"Repeated observation across prompts." if len(rows)>1 else "Single prompt observation; validate with additional runs."})
    for domain, rows in source_rows.items():
        if len(rows) < 2: continue
        opportunities.append({"title":f"Review recurring third-party source: {domain}", "observed_finding":f"The domain was cited in {len(rows)} successful responses.",
          "prompt_ids":sorted({r["prompt_id"] for r,c in rows}), "evidence":[{"prompt_id":r["prompt_id"],"excerpt":(r.get("answer") or "")[:300],"source_urls":[c["url"]]} for r,c in rows],
          "business_relevance":"Repeated editorial or community visibility may shape buyer research.", "recommended_action":"Review relevance and accuracy; consider expert commentary or original research where it serves the publication and audience.",
          "priority":"Medium", "confidence":"Medium", "priority_reason":"Repeated citations suggest useful research visibility.", "confidence_reason":"Repeated observations, but citation causes are unknown."})
    return opportunities
