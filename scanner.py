"""OpenAI Responses API scanner with resumable SQLite run records."""
from __future__ import annotations
import json, logging, sqlite3, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from openai import OpenAI
from analyzer import enrich_result
from config import ROOT

LOG = logging.getLogger(__name__)
DB_PATH = ROOT / "data" / "runs.sqlite3"

def init_db(path: Path = DB_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS results (
          run_id TEXT NOT NULL, prompt_id TEXT NOT NULL, prompt_text TEXT NOT NULL,
          intent TEXT, journey_stage TEXT, topic TEXT, engine TEXT, model TEXT,
          timestamp TEXT NOT NULL, status TEXT NOT NULL, answer TEXT, citations_json TEXT,
          raw_path TEXT, error TEXT, analysis_json TEXT,
          PRIMARY KEY(run_id, prompt_id))""")

def extract_citations(response: Any) -> list[dict]:
    """Read only actual url_citation annotations exposed in response output."""
    citations, seen = [], set()
    for item in getattr(response, "output", []) or []:
        for content in getattr(item, "content", []) or []:
            for ann in getattr(content, "annotations", []) or []:
                typ = getattr(ann, "type", None) if not isinstance(ann, dict) else ann.get("type")
                if typ != "url_citation":
                    continue
                get = (lambda k: ann.get(k)) if isinstance(ann, dict) else (lambda k: getattr(ann, k, None))
                url = get("url")
                if url and url not in seen:
                    seen.add(url); citations.append({"url": url, "title": get("title") or ""})
    return citations

def response_dump(response: Any) -> dict:
    try:
        if hasattr(response, "model_dump"):
            return response.model_dump(mode="json")
        return json.loads(response.model_dump_json())
    except Exception:
        return {"response_id": getattr(response, "id", None), "output_text": getattr(response, "output_text", "")}

def run_scan(prompts: list[dict], config: dict, run_id: str, resume: bool = True,
             db_path: Path = DB_PATH, client: Any = None, sleep_seconds: float = 0.25) -> list[dict]:
    init_db(db_path)
    if client is None:
        if not config.get("api_key"):
            raise ValueError("OPENAI_API_KEY is not set. Add it to .env before a live scan.")
        client = OpenAI(api_key=config["api_key"], timeout=90, max_retries=0)
    brand, competitors = config["brand"], config["competitors"]
    model = config.get("model", "gpt-4.1-mini")
    with sqlite3.connect(db_path) as db:
        done = {x[0] for x in db.execute("SELECT prompt_id FROM results WHERE run_id=? AND status='success'", (run_id,))} if resume else set()
    for prompt in prompts:
        if prompt["prompt_id"] in done: continue
        timestamp = datetime.now(timezone.utc).isoformat()
        base = (run_id, prompt["prompt_id"], prompt["prompt_text"], prompt["intent"], prompt["buyer_journey_stage"], prompt["topic"], "openai_responses_web_search", model, timestamp)
        error = None; response = None
        for attempt in range(3):
            try:
                response = client.responses.create(model=model, input=prompt["prompt_text"], tools=[{"type": "web_search"}], max_tool_calls=3)
                break
            except Exception as exc:
                error = f"{type(exc).__name__}: {exc}"
                LOG.warning("Prompt %s failed on attempt %d: %s", prompt["prompt_id"], attempt + 1, error)
                if attempt < 2: time.sleep(2 ** attempt)
        if response is None:
            with sqlite3.connect(db_path) as db:
                db.execute("INSERT OR REPLACE INTO results VALUES (?,?,?,?,?,?,?,?,?,'failed',NULL,'[]',NULL,?,NULL)", (*base, error))
            continue
        answer = getattr(response, "output_text", "") or ""
        citations = extract_citations(response)
        analysis = enrich_result(answer, citations, brand, competitors)
        raw_dir = db_path.parent / "raw" / run_id; raw_dir.mkdir(parents=True, exist_ok=True)
        raw_path = raw_dir / f"{prompt['prompt_id']}.json"
        raw_path.write_text(json.dumps(response_dump(response), ensure_ascii=False, indent=2), encoding="utf-8")
        with sqlite3.connect(db_path) as db:
            db.execute("INSERT OR REPLACE INTO results VALUES (?,?,?,?,?,?,?,?,?,'success',?,?,?,?,?)",
                (*base, answer, json.dumps(citations), str(raw_path), None, json.dumps(analysis)))
        time.sleep(sleep_seconds)
    return load_results(run_id, db_path)

def load_results(run_id: str | None = None, db_path: Path = DB_PATH) -> list[dict]:
    init_db(db_path)
    with sqlite3.connect(db_path) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT * FROM results" + (" WHERE run_id=?" if run_id else "") + " ORDER BY timestamp", ((run_id,) if run_id else ())).fetchall()
    result=[]
    for row in rows:
        d=dict(row); d["citations"] = json.loads(d.pop("citations_json") or "[]"); d.update(json.loads(d.pop("analysis_json") or "{}")); result.append(d)
    return result
