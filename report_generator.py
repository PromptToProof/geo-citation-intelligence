"""CSV and standalone HTML report exports."""
import csv, html, json
from collections import Counter, defaultdict
from pathlib import Path
from analyzer import metrics
from opportunity_engine import generate_opportunities
from source_classifier import classify_domain, normalize_domain

def export_csv(results: list[dict], path: str | Path) -> Path:
    path=Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fields=["data_label","run_id","prompt_id","prompt_text","intent","journey_stage","topic","status","answer","brand_mentioned","brand_recommended","brand_cited","competitors_mentioned","competitors_recommended","competitors_cited","cited_domains","error"]
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in results:
            row={k:json.dumps(r.get(k),ensure_ascii=False) if isinstance(r.get(k),list) else r.get(k,"") for k in fields}
            row["data_label"]="SYNTHETIC DEMONSTRATION" if str(r.get("run_id","")).startswith("SYNTHETIC") else "LIVE API RESULT"
            w.writerow(row)
    return path

def export_html(results: list[dict], config: dict, path: str | Path) -> Path:
    path=Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    m=metrics(results,config["brand"],config["competitors"]); ops=generate_opportunities(results,config.get("source_mappings",{}))
    def pct(v): return "n/a" if v["percent"] is None else f'{v["percent"]}% ({v["count"]}/{v["denominator"]})'
    opportunity_rows="".join(f"<tr><td>{html.escape(o['title'])}</td><td>{html.escape(o['observed_finding'])}</td><td>{html.escape(', '.join(o['prompt_ids']))}</td><td>{html.escape(o['recommended_action'])}</td><td>{o['priority']}</td><td>{o['confidence']}</td></tr>" for o in ops)
    competitor_rows="".join(f"<tr><td>{html.escape(name)}</td><td>{pct(v['mention'])}</td><td>{pct(v['citation'])}</td><td>{pct(v['recommendation'])}</td></tr>" for name,v in m["competitors"].items())
    grouped=defaultdict(list)
    for r in results:
        if r.get("status")=="success":
            grouped["Intent: "+str(r.get("intent") or "unspecified")].append(r)
            if r.get("journey_stage"): grouped["Journey: "+str(r["journey_stage"])].append(r)
    group_rows=[]
    for label,subset in sorted(grouped.items()):
        gm=metrics(subset,config["brand"],config["competitors"])
        group_rows.append(f"<tr><td>{html.escape(label)}</td><td>{gm['successful']}</td><td>{pct(gm['brand_mention'])}</td><td>{pct(gm['brand_citation'])}</td><td>{pct(gm['brand_recommendation'])}</td></tr>")
    domain_responses=defaultdict(set); domain_categories={}; competitor_urls=defaultdict(set)
    for r in results:
        if r.get("status")!="success": continue
        for c in r.get("citations",[]):
            domain=normalize_domain(c.get("url", ""))
            if not domain: continue
            domain_responses[domain].add(r.get("prompt_id")); domain_categories[domain]=classify_domain(domain,config.get("source_mappings",{}))
            for competitor in config["competitors"]:
                if any(domain==normalize_domain(d) or domain.endswith("."+normalize_domain(d)) for d in competitor.get("domains",[])):
                    competitor_urls[competitor["name"]].add(c.get("url"))
    source_rows="".join(f"<tr><td>{html.escape(d)}</td><td>{len(ps)}</td><td>{html.escape(domain_categories[d])}</td></tr>" for d,ps in sorted(domain_responses.items(),key=lambda item:(-len(item[1]),item[0])))
    repeated_urls="".join(f"<li><strong>{html.escape(name)}</strong>: {', '.join(html.escape(u) for u in sorted(urls))}</li>" for name,urls in competitor_urls.items() if urls)
    synthetic=bool(results) and all(str(r.get("run_id","")).startswith("SYNTHETIC") for r in results)
    label="<p><strong>SYNTHETIC DEMONSTRATION DATA — not API results or evidence of current AI visibility.</strong></p>" if synthetic else ""
    body=f"""<!doctype html><html><head><meta charset='utf-8'><title>GEO Citation Intelligence report</title><style>body{{font:16px system-ui;max-width:1100px;margin:40px auto;color:#203040}}table{{border-collapse:collapse;width:100%;margin:12px 0 28px}}td,th{{border:1px solid #ccd4dd;padding:9px;text-align:left;vertical-align:top}}th{{background:#eef3f7}}.note{{background:#fff6dc;padding:12px}}</style></head><body><h1>GEO Citation Intelligence</h1>{label}<h2>Executive summary</h2><p>Run records: {m['attempted']} attempted; {m['successful']} successful; {m['failed']} failed. No composite GEO score is calculated.</p><ul><li>Ritual mention: {pct(m['brand_mention'])}</li><li>Ritual citation: {pct(m['brand_citation'])}</li><li>Ritual recommendation: {pct(m['brand_recommendation'])}</li></ul><h3>Competitor comparison</h3><table><tr><th>Competitor</th><th>Mention</th><th>Citation</th><th>Recommendation</th></tr>{competitor_rows}</table><h2>AI visibility analysis</h2><table><tr><th>Segment</th><th>Successful</th><th>Ritual mention</th><th>Ritual citation</th><th>Ritual recommendation</th></tr>{''.join(group_rows)}</table><h2>Citation source analysis</h2><table><tr><th>Domain</th><th>Successful responses citing domain</th><th>Configured category</th></tr>{source_rows}</table><h3>Competitor cited URLs</h3><ul>{repeated_urls}</ul><h2>Citation opportunity analysis and action plan</h2><table><tr><th>Opportunity</th><th>Observed finding</th><th>Supporting prompts</th><th>Recommended marketing action</th><th>Priority</th><th>Confidence</th></tr>{opportunity_rows}</table><p class='note'>Recommendations are analytical interpretations, not evidence of why an AI system cited a source. Supplement claims require human review.</p></body></html>"""
    path.write_text(body,encoding="utf-8"); return path
