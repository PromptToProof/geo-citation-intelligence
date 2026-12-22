import pandas as pd
from pathlib import Path
from prompt_manager import load_prompts, validate_prompts

def test_prompt_dataset_has_unique_ids_and_diverse_intents():
    df=pd.read_csv(Path(__file__).parents[1]/"prompts.csv")
    assert len(df)==24 and df.prompt_id.is_unique
    assert df.intent.nunique()>=4
    assert df.prompt_text.str.casefold().is_unique
    assert (df.brand_specific.astype(str).str.lower()=="true").sum() < len(df)/2
    assert validate_prompts(df)==[]

def test_duplicate_text_is_reported():
    frame=load_prompts(Path(__file__).parents[1]/"prompts.csv")
    frame.loc[1,"prompt_text"]=frame.loc[0,"prompt_text"].upper()
    assert any("Duplicate prompt_text" in issue for issue in validate_prompts(frame))
