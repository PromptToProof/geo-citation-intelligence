# Metrics definitions

All percentages show `count / denominator`. The denominator is successful responses in the filtered group. Failed attempts are separately reported and are never silently described as successful coverage. Each response contributes at most one observation to each entity/metric, regardless of repeated mentions or citations within that answer.

- **Mention rate:** successful answers containing a configured brand alias divided by successful responses.
- **Citation rate:** successful answers with an annotated citation URL on a configured brand domain divided by successful responses.
- **Recommendation rate:** successful answers that match a recommendation phrase and a configured brand alias divided by successful responses. This is heuristic.
- **Competitor mention/citation/recommendation rates:** same measurement per configured competitor.
- **Third-party citation frequency:** successful answers containing at least one citation for a domain, counted once per answer/domain.
- **Citation gap frequency:** successful responses citing at least one competitor domain while citing no configured Ritual domain.

No aggregate GEO score is calculated. Rates from small samples can be volatile and are descriptive, not causal.
