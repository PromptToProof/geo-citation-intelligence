from source_classifier import normalize_domain, classify_domain

def test_domain_normalization():
    assert normalize_domain("https://www.Example.com/path") == "example.com"

def test_explicit_mapping_wins_and_unknown_stays_unknown():
    assert classify_domain("store.example.com",{"example.com":"editorial_publication"})=="editorial_publication"
    assert classify_domain("oddsite.example")=="unknown_needs_review"

def test_conservative_known_community_rule():
    assert classify_domain("https://reddit.com/r/example")=="forum_community"
