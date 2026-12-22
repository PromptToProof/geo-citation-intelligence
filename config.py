"""Configuration loading and safe project paths."""
from __future__ import annotations

import json
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

def load_config(path: Path | str | None = None) -> dict:
    config_path = Path(path) if path else ROOT / "config.json"
    with config_path.open(encoding="utf-8") as handle:
        config = json.load(handle)
    config.setdefault("brand", {})
    config.setdefault("competitors", [])
    config.setdefault("source_mappings", {})
    config["api_key"] = os.getenv("OPENAI_API_KEY", "")
    return config
