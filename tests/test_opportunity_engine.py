from opportunity_engine import generate_opportunities
from report_generator import export_csv, export_html
import csv

def test_opportunities_keep_evidence_traceability():
    row={"status":"success","prompt_id":"P7","topic":"testing","answer":"Synthetic visible excerpt.","competitors_cited":["Thorne"],"brand_cited":False,"brand_mentioned":False,"citations":[{"url":"https://thorne.com/example"}]}
    ops=generate_opportunities([row])
    assert ops and "P7" in ops[0]["prompt_ids"]
    assert ops[0]["evidence"][0]["excerpt"]=="Synthetic visible excerpt."
    assert ops[0]["evidence"][0]["source_urls"]==["https://thorne.com/example"]

def test_no_opportunity_from_failed_call():
    assert generate_opportunities([{"status":"failed","prompt_id":"P"}])==[]

def test_demo_exports_are_labeled_synthetic(tmp_path):
    row={"run_id":"SYNTHETIC-DEMO","prompt_id":"D1","status":"success","answer":"Example","brand_mentioned":False,"brand_cited":False,"brand_recommended":False,"competitors_mentioned":[],"competitors_cited":[]}
    config={"brand":{"name":"Ritual","aliases":[],"domains":["ritual.com"]},"competitors":[]}
    csv_path=export_csv([row],tmp_path/"demo.csv")
    html_path=export_html([row],config,tmp_path/"demo.html")
    with csv_path.open(encoding="utf-8-sig") as f: assert next(csv.DictReader(f))["data_label"]=="SYNTHETIC DEMONSTRATION"
    assert "SYNTHETIC DEMONSTRATION DATA" in html_path.read_text(encoding="utf-8")
