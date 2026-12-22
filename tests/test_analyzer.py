from analyzer import mentions, explicit_recommendation, metrics, enrich_result, health_claim_flags

BRAND={"name":"Ritual","aliases":["Ritual Vitamins"],"domains":["ritual.com"]}
COMP=[{"name":"Thorne","aliases":[],"domains":["thorne.com"]}]

def test_alias_matching_has_boundaries():
    assert mentions("Ritual Vitamins is discussed", BRAND)
    assert not mentions("spiritual vitamins", BRAND)

def test_recommendation_is_separate_from_mention():
    assert explicit_recommendation("I recommend Ritual", BRAND)
    assert not explicit_recommendation("Ritual is mentioned", BRAND)
    assert not explicit_recommendation("I recommend Thorne. Ritual is also mentioned.", BRAND)

def test_metrics_show_denominators_and_separate_failures():
    rows=[{"status":"success","brand_mentioned":True,"brand_cited":False,"brand_recommended":False,"competitors_mentioned":[],"competitors_cited":[]}, {"status":"failed"}]
    m=metrics(rows,BRAND,COMP)
    assert m["brand_mention"]=={"count":1,"denominator":1,"percent":100.0}
    assert m["failed"]==1 and m["attempted"]==2

def test_enrich_detects_real_cited_domain():
    out=enrich_result("Ritual is an option",[{"url":"https://www.ritual.com/pages/about"}],BRAND,COMP)
    assert out["brand_mentioned"] and out["brand_cited"]

def test_health_claim_language_is_flagged_for_review():
    assert "treatment/cure language" in health_claim_flags("This product cures fatigue.")
    assert health_claim_flags("The label lists ingredients.")==[]
