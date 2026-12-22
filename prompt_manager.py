"""Load and validate the editable buyer prompt CSV."""
import pandas as pd
from pathlib import Path

REQUIRED={"prompt_id","prompt_text","intent","buyer_journey_stage","topic","target_market","brand_specific","competitor_association"}
INTENTS={"informational","commercial investigation","comparison","transactional","brand discovery"}

def validate_prompts(frame: pd.DataFrame) -> list[str]:
    errors=[]
    missing=REQUIRED-set(frame.columns)
    if missing: return ["Missing columns: " + ", ".join(sorted(missing))]
    if frame.prompt_id.isna().any() or (frame.prompt_id.astype(str).str.strip()=="").any(): errors.append("Every prompt needs a unique prompt_id.")
    if frame.prompt_id.duplicated().any(): errors.append("Duplicate prompt_id values found.")
    if frame.prompt_text.isna().any() or (frame.prompt_text.astype(str).str.strip()=="").any(): errors.append("Every prompt needs prompt_text.")
    folded=frame.prompt_text.fillna("").str.strip().str.casefold()
    if folded.duplicated().any(): errors.append("Duplicate prompt_text values found (case-insensitive).")
    bad=set(frame.intent.dropna().str.lower())-INTENTS
    if bad: errors.append("Unsupported intent values: " + ", ".join(sorted(bad)))
    if frame.prompt_id.nunique()<8: errors.append("Prompt diversity check: fewer than 8 unique prompts.")
    if frame.intent.nunique()<3: errors.append("Prompt diversity check: fewer than 3 intent categories.")
    return errors

def load_prompts(path: str|Path) -> pd.DataFrame:
    frame=pd.read_csv(path,keep_default_na=False)
    errors=validate_prompts(frame)
    if errors: raise ValueError("Invalid prompt file: " + "; ".join(errors))
    return frame
