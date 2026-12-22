from types import SimpleNamespace
from pathlib import Path
from scanner import extract_citations, run_scan, load_results

def test_extract_only_annotation_citations():
    ann=SimpleNamespace(type="url_citation",url="https://example.com/a",title="A")
    text=SimpleNamespace(type="output_text",text="URL in plain text https://ignored.example",annotations=[ann])
    response=SimpleNamespace(output=[SimpleNamespace(content=[text])])
    assert extract_citations(response)==[{"url":"https://example.com/a","title":"A"}]

def test_missing_annotations_returns_empty():
    assert extract_citations(SimpleNamespace(output=[]))==[]

def test_failed_api_is_saved_and_resumable(tmp_path):
    class Broken:
        def responses(self): pass
    class Client:
        class responses:
            @staticmethod
            def create(**kwargs): raise RuntimeError("offline")
    prompts=[{"prompt_id":"P","prompt_text":"question","intent":"info","buyer_journey_stage":"awareness","topic":"x"}]
    config={"brand":{"name":"Ritual","aliases":[],"domains":["ritual.com"]},"competitors":[],"model":"test"}
    result=run_scan(prompts,config,"x",db_path=tmp_path/"a.db",client=Client(),sleep_seconds=0)
    assert result[0]["status"]=="failed"
    assert load_results("x",tmp_path/"a.db")[0]["error"].startswith("RuntimeError")

def test_successful_response_saves_answer_and_annotated_citation(tmp_path):
    annotation=SimpleNamespace(type="url_citation",url="https://ritual.com/page",title="Ritual page")
    content=SimpleNamespace(annotations=[annotation])
    response=SimpleNamespace(output_text="Ritual is mentioned.",output=[SimpleNamespace(content=[content])],model_dump=lambda mode="json": {"id":"demo"})
    class Client:
        class responses:
            @staticmethod
            def create(**kwargs): return response
    prompt={"prompt_id":"P2","prompt_text":"question","intent":"info","buyer_journey_stage":"awareness","topic":"x"}
    config={"brand":{"name":"Ritual","aliases":[],"domains":["ritual.com"]},"competitors":[],"model":"test"}
    rows=run_scan([prompt],config,"good",db_path=tmp_path/"success.db",client=Client(),sleep_seconds=0)
    assert rows[0]["status"]=="success" and rows[0]["brand_cited"]
    assert rows[0]["citations"]==[{"url":"https://ritual.com/page","title":"Ritual page"}]
