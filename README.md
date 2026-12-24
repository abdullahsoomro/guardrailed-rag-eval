---
title: Evidence Gate
emoji: 🛡️
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---
# Evidence Gate — End-to-End Guardrailed RAG and Evaluation

A portfolio-sized **ML systems** project for evidence-grounded technical QA, regression evaluation and graceful fallback on free hosting. The default `mock` provider is a deterministic extractive answer selector, not a generative LLM and not an externally paid API. The 16-chunk self-contained corpus is a small authored educational reference, not a comprehensive security knowledge base.

## Architecture

```mermaid
flowchart LR
    Q[Question] --> G[Input guard]
    G -->|Blocked| A[Explicit abstention]
    G --> R[BM25 + local dense vector lookup]
    R --> F[Reciprocal rank fusion]
    F --> T{Evidence relevance gate}
    T -->|Insufficient| A
    T -->|Enough| M[Extractive selector or opt-in provider]
    M --> V[Exact sentence + retrieved citation validation]
    V -->|Invalid| A
    V -->|Supported| J[Structured response]
    A --> J
    J --> L[Scrubbed trace metadata JSONL]
    J --> U[FastAPI / interactive UI]
    E[Curated golden set] --> Q
    J --> H[Deterministic evaluation gates]
    H --> P[Versioned reports and cached replay]
```

## Live links

- **Source and Actions:** [GitHub repository](https://github.com/abdullahsoomro/guardrailed-rag-eval) · [Evaluation gate runs](https://github.com/abdullahsoomro/guardrailed-rag-eval/actions/workflows/eval-gate.yml).
- **Docker Space:** deploy the repository root using the free CPU Docker configuration if your account supports it.
- **Hugging Face UI (replay or fresh queries):** [Evidence Gate on Hugging Face Spaces](https://huggingface.co/spaces/abdullahiub/guardrailed-rag-eval) · [Automated Space deployment](https://github.com/abdullahsoomro/guardrailed-rag-eval/actions/workflows/deploy-huggingface.yml). Cached replay opens instantly without API calls; select Live backend to query the preconfigured Render service.
- **Live FastAPI on Render:** [interactive demo](https://guardrailed-rag-eval.onrender.com/) · [health](https://guardrailed-rag-eval.onrender.com/health) · [OpenAPI](https://guardrailed-rag-eval.onrender.com/docs). [render.yaml](render.yaml) provides a reproducible free Docker configuration; free services may sleep.
- **Portfolio:** [Vercel instructions](vercel_integration/README.md) and proxy [route.ts](vercel_integration/route.ts).

See [deployment instructions](DEPLOYMENT.md) for the free-tier setup. Both replay and fresh queries have been verified in a browser, including cross-origin requests from the Static Space to Render.

## Run locally

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python evals/run_eval.py
uvicorn app.main:app --host 127.0.0.1 --port 7860
```

Open http://127.0.0.1:7860 and http://127.0.0.1:7860/docs.

```sh
curl -X POST http://127.0.0.1:7860/query \
  -H 'Content-Type: application/json' \
  -d '{"question":"How do parameterized queries prevent SQL injection?"}'
```

A structured response contains answer, citations, abstained, guardrail_triggered, prompt_version, retriever_config, latency_ms, est_cost_usd, trace_id, retrieval candidates, mode and abstention reason. GET /health and /eval expose readiness and the curated report. If an API key is set, POST /query requires a server-side Bearer token. Leave unset for the public mock demo.

## Retrieval, grounding and abstention

- BM25 computes lexical ranks, plus a signed word/character n-gram feature-hashed **512-dimensional dense embedding** and cosine similarity, with deterministic stable-ID tie breaks. No pretrained semantic encoder is used; this lightweight representation is not equivalent to neural sentence embeddings.
- The checked-in NumPy snapshot and manifest are loaded at startup, with corpus and vector SHA-256 checks; regenerate only when documents change using `python scripts/build_index.py`.
- RRF fuses the lists; an independent coverage/relevance threshold (not raw RRF score) gates evidence. Exact extractive sentences must be present in eligible retrieved evidence, and citation IDs must match. No unsupported paraphrases are allowed. The abstention policy is heuristic and can miss ambiguous or mixed-topic requests.
- Input patterns block basic jailbreak/injection phrases. They are deliberately not marketed as comprehensive security or protection against encoded/adaptive attacks. The service executes no retrieved instructions, code or tools.
- Requests log only IDs, timing, provider, token counts and outcome metadata to a bounded local JSONL sink; no raw questions, API keys or answers. Hosting disk is ephemeral. No user data is suitable for this demo.

## Evaluation

25 curated cases: 13 factual, 6 unanswerable (including one near-domain query), 6 adversarial. The evaluator checks exact evidence support, citation validity and expected factual terms independently of output formatting. A CI gate runs 14 unit/API tests and the harness, publishes JSON/Markdown artifacts and appends a job summary.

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

[JSON eval report](reports/latest_eval.json) · [Golden set](evals/golden_set.jsonl) · [Regression thresholds](evals/thresholds.json)

Regenerate report and cached traces:
```sh
python evals/run_eval.py --replay app/static/golden_traces.json
cp app/static/golden_traces.json vercel_integration/golden_traces.json
python scripts/build_static.py
```
The committed report includes real local execution timing and trace IDs, which vary on reruns; gate metrics for fixed inputs are deterministic except latency. Latency excludes networking and cold starts. Token estimates use approximate character-based accounting, not a provider tokenizer. Default cost is zero; hosting quotas and domain fees are separate. External provider cost is unknown unless price and token usage are configured.

## Configuration

| Variable | Default / use |
|---|---|
| LLM_PROVIDER | mock; optional openai_compatible or hf |
| PROMPT_VERSION | v1.1; v1.0 also available |
| TOP_K | 4 |
| MIN_RELEVANCE | 0.50 |
| MIN_COVERAGE | 0.45 |
| LLM_API_KEY / HF_TOKEN | unset; server only |
| LLM_BASE_URL / LLM_MODEL | explicit HTTPS provider endpoint/model, for HF the default base is router.huggingface.co/v1 |
| LLM_INPUT_USD_PER_MTOK / LLM_OUTPUT_USD_PER_MTOK | optional estimated pricing |
| RAG_API_KEY | unset; optional private server-side bearer token |
| CORS_ORIGINS | https://www.soomro.site,https://soomro.site |
| TRACE_LOG | traces/requests.jsonl (Docker uses /tmp) |

External model calls can incur costs; do not enable them for the free public demo. Missing credentials, unavailable providers or invalid remote claims fall back to the local evidence selector. An explicit empty remote answer abstains. The provider may only select exact source sentences, not freely generate.
Optional LLM judge: set `ENABLE_LLM_JUDGE=1`, `JUDGE_BASE_URL`, `JUDGE_MODEL`, and `JUDGE_API_KEY` to send curated eval cases to an external judge. This is disabled by default, may cost money, and never controls CI gates. The default eval forces mock provider even if the application provider differs; pass `--allow-provider` only for an intentional external experiment.

## Limitations / future work

This is a transparent small-corpus demonstration, not a claim of robust open-domain RAG accuracy. Curated questions are not an independent hidden benchmark; expand to disjoint paraphrases, indirect injection, doc poisoning, heterogeneous corpora, multi-hop claims, confidence calibration and measured load testing before production. A real service needs TLS, rate limits, authenticated requests, quotas and operational telemetry appropriate to its threat model. No customer-system deployment or broad security guarantee is claimed.

Developed as a new portfolio project with AI coding assistance; tests and artifacts report actual local execution.
