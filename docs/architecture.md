# Architecture

Streamlit (`app.py`) handles prompt editing, run selection, filters, visualization and export. The prompt manager validates CSV inputs. The scanner uses the official SDK, extracts annotations, stores SQLite rows and keeps raw response representations under ignored local data paths. Analysis converts answers and citation domains into distinct flags and denominator-based metrics. Source rules are explicit configuration. The opportunity engine creates structured evidence-linked hypotheses. The report generator exports CSV and HTML.

The SQLite primary key `(run_id, prompt_id)` supports replacement of an interrupted/failed item on retry. Resume skips completed successes; failed prompts can be retried. Raw responses and local DB are excluded from version control by `.gitignore`.
