# GEO Citation Intelligence

An independent portfolio research app for examining how an AI search workflow answers buyer-intent questions about Ritual Women's Multivitamin 18+ and related supplement brands. This is not a Geology client project and does not represent Geology's results.

## What it does

- Manages a diverse CSV prompt set and checks IDs, duplicate text, intent values and basic diversity.
- Runs one OpenAI Responses API request per prompt with hosted `web_search`; captures only actual URL citation annotations.
- Tracks mentions, recommendations and citations as separate measures with successful-response denominators.
- Saves run history in SQLite and raw response representations locally for audit and debugging.
- Classifies sources using configurable domain mappings and conservative rules.
- Generates evidence-linked citation gap and repeated-source opportunities for human review.
- Shows a Streamlit dashboard and exports CSV and HTML reports.
- Includes a visibly synthetic demo fixture that never represents live results.

## Architecture

`app.py` is the Streamlit UI. `scanner.py` calls the Responses API and writes records to SQLite. `analyzer.py` extracts entity evidence and metrics. `source_classifier.py` applies editable domain rules. `opportunity_engine.py` produces traceable rule-based recommendations. `report_generator.py` exports reports. Configuration is in `config.json`; buyer prompts are in `prompts.csv`.

## Quick start (Windows)

See [RUNNING_THE_PROJECT.md](RUNNING_THE_PROJECT.md) for beginner-friendly steps. The short version:

```cmd
cd path\to\geo-citation-intelligence
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
copy .env.example .env
py -m streamlit run app.py
```

Demo mode requires no API key. To run a live scan, add `OPENAI_API_KEY` in `.env`. Each selected prompt makes one API request; web search and model tokens are billable. Review current API pricing before running a full scan.

## Configuration

Edit `config.json` to change the brand, competitor registry, model and source-domain mappings. Each competitor has its own aliases and domains. Edit prompts in the Prompt explorer or directly in `prompts.csv`. Do not put credentials in config files.

## Metrics

Rates are successful responses containing the relevant evidence divided by all successful responses in the displayed group. Failed calls remain visible in attempted/success/failed totals but are not included in rate denominators. A response counts at most once per entity and measure. There is no composite GEO score. Full definitions and limitations are in `docs/metrics.md`.

## Screenshots

No screenshots are included yet. A screenshot should be added after launching the dashboard locally.

## Tests

```cmd
py -m pytest
```

## Important limitations

One response per prompt is a snapshot, not a stable share-of-voice estimate. Results depend on model, time and search conditions. Citation does not prove why a source was cited or validate its claims. Recommendation detection is heuristic. Domain classification can be uncertain. Health and advertising claims need qualified human review. The app is marketing intelligence, not medical advice or clinical evidence.

## License

MIT is the project's chosen open-source license. See [LICENSE](LICENSE).

## Future development

Possible next steps include repeat-run variance analysis, more thorough analysis, richer configurable intent/topic views, validation workflows for domain mappings, and a reviewed content inventory connector for Ritual's public pages.

Project development conventions are in [docs/development_rules.md](docs/development_rules.md). The workspace's pre-existing root `AGENTS.md` is read-only project context and was preserved.
