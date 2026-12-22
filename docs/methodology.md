# Research methodology

## Sampling

The initial 24 prompts cover information seeking, commercial investigation, comparison, transactional and brand discovery intents. They represent a structured exploratory sample, not a statistically representative market panel. Brand-neutral prompts dominate to reduce brand priming; a smaller set tests brand-specific discovery and comparison.

## Collection

Each prompt is sent independently to the configured OpenAI Responses API model with hosted web search. The answer, actual URL citation annotations, model, timestamp, run ID and status are recorded. Search and answer conditions can change, so runs are time-specific snapshots. A retry is attempted up to three times. Successful records are resumable by run and prompt ID.

## Interpretation

Brand and competitor mentions are alias-based text matches. Recommendations use transparent phrase heuristics and are not semantic judgments. Citations are only those supplied as URL citation annotations. Domain category is assigned by exact/subdomain mapping, a small set of conservative rules, or unknown. Human review is needed for ambiguous entities, domains and health claims.

## Opportunity generation

Rule-triggered opportunities group prompts where competitors were cited without a Ritual citation, where Ritual was mentioned without a citation, or where neither brand mention nor citation occurred. Repeated third-party sources are surfaced for review. Each opportunity points to prompt IDs, excerpts and URLs. Suggested actions are hypotheses based on observed patterns; the system does not infer why a model cited any source.

## Safety

The product is marketing intelligence, not medical advice. Do not use generated answers as clinical evidence. Review health and advertising statements against appropriate authoritative evidence before making marketing claims.
