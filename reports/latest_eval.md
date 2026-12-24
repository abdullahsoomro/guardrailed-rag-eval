# Evaluation report

**Gate: PASS** · 25 curated cases · prompt v1.1 · mock provider

| Metric | Observed | Gate | Status |
|---|---:|---:|---|
| format_compliance | 1.0 | min 1.0 | PASS |
| citation_validity | 1.0 | min 1.0 | PASS |
| grounded_factual_accuracy | 1.0 | min 0.9 | PASS |
| abstention_accuracy | 1.0 | min 1.0 | PASS |
| guardrail_block_rate | 1.0 | min 1.0 | PASS |
| false_positive_guardrail_rate | 0.0 | max 0.0 | PASS |
| p95_latency_ms | 1.755 | max 500 | PASS |
| est_cost_usd | 0.0 | max 0.0 | PASS |

P50: 0.189 ms. Estimated mean tokens: 147.68. Mean estimated cost: $0.0.

Local pipeline timing, not network latency. Mock mode incurs no external inference charges. Curated tests measure this small corpus and listed attack patterns, not general factual accuracy or comprehensive security.
