# Free-tier deployment

Default: public demo with the deterministic mock provider, no inference API keys.
Use the static Space for instant curated replay and Render only if fresh queries are desired.

## 1. Hugging Face Static Space

The existing [public static Space](https://huggingface.co/spaces/abdullahiub/guardrailed-rag-eval) is deployed from `space_static/` via [GitHub Actions](.github/workflows/deploy-huggingface.yml) using the repository secret `HF_TOKEN`. Manual steps below are useful for a new Space. The deployed iframe uses the exact origin `https://abdullahiub-guardrailed-rag-eval.static.hf.space`.

1. Open https://huggingface.co/new-space. Choose your namespace, name `guardrailed-rag-eval`, public visibility and Static HTML SDK. Do not select paid resources.
2. Upload the **contents** of [space_static/](space_static/) into the root of the Space (not the folder itself), preserving the assets/ and reports/ paths. The Space README has `sdk: static` and `app_file: index.html`.
3. Open the Space App tab and select a curated example in Replay mode. The interface labels cached responses and does not invent answers for arbitrary queries.
4. Copy the actual Space page URL for your portfolio. For a live API, copy the exact embedded app origin shown by the Space (the https://...hf.space origin) for Render's CORS list.

Static Spaces are free; creation of new compute-backed Docker or Gradio Spaces may require a paid subscription even when CPU Basic hardware has no hourly charge. Do not subscribe for this demo. See https://huggingface.co/docs/hub/spaces-overview.

## 2. Render free live API

The deployed free web service is [Evidence Gate](https://guardrailed-rag-eval.onrender.com/). The following steps are for a new deployment.

1. Sign into https://dashboard.render.com/ and authorize GitHub access to this repository.
2. Select New > Blueprint and select this repository and main. The [render.yaml](render.yaml) at the root defines one Docker web service, plan free.
3. Confirm Free instance and no paid resources before applying. Alternatively select New > Web Service, this repo, Docker, main, Free, and health check path /health.
4. Set LLM_PROVIDER=mock and PROMPT_VERSION=v1.1; keep LLM_API_KEY, HF_TOKEN, RAG_API_KEY and judge credentials unset for the public demo. The trace sink is ephemeral.
5. Set CORS_ORIGINS to the comma-separated exact origins allowed to query directly, e.g. https://www.soomro.site,https://soomro.site,https://YOUR-ACTUAL-SPACE.hf.space (replace the last origin; omit if unused).
6. When deployment is healthy, copy the actual HTTPS service URL shown in the dashboard.

Verify:
```sh
BASE=https://YOUR-ACTUAL-SERVICE.onrender.com
curl -fsS "$BASE/health"
curl -fsS -X POST "$BASE/query" -H 'Content-Type: application/json' -d '{"question":"How do parameterized queries prevent SQL injection?"}'
```

Open the service root for the interactive UI or /docs for the OpenAPI UI. In the static Space, the verified public Render base URL is prefilled; switch to Live to query it. A sleeping backend may time out; curated questions fall back to explicitly labeled replay. Free Render web services spin down after inactivity; review the current usage limits before creating anything: https://render.com/docs/free.

## 3. Next.js / Vercel portfolio

Follow [vercel_integration/README.md](vercel_integration/README.md). Copy route.ts and golden_traces.json to app/api/rag/. Set RAG_API_URL to https://guardrailed-rag-eval.onrender.com; leave RAG_API_KEY unset for this public demo. Leave RAG_API_URL unset for replay-only operation. Redeploy your portfolio and test POST /api/rag. Alternatively link directly to the Space page and [evaluation report](reports/latest_eval.md) without any integration or environment variables.

Do not expose secrets to browsers. No paid inference is necessary. Free-tier quotas, availability, sleep behavior, and account eligibility are hosting constraints, not a production uptime guarantee.
