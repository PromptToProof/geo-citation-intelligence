# Development rules

- Keep API calls in `scanner.py`; do not scrape citation URLs from answer text.
- Preserve run IDs, prompt IDs, timestamps, statuses and evidence links through reports.
- Keep demo fixtures clearly synthetic and separate from live records.
- Never commit `.env`, raw API responses, SQLite run history or credentials.
- Keep health-claim safeguards and the human-review boundary visible.
- Add or update tests for extraction, metrics, persistence, prompt validation and opportunity evidence.
- Use the `py -m pytest` command in the Windows virtual environment before handing off changes.
- Explain metric denominators and analytical assumptions in `docs/`.

The workspace root already contains a read-only ChatGPT project `AGENTS.md`. It governs this mirror's `sources/` directory and must remain untouched. These project-specific rules are kept here instead of replacing that file.
