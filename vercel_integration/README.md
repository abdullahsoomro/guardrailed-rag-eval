# Next.js / Vercel integration

No account changes or paid plan are necessary to use the source. For a live backend, set server-only environment variables:

- `RAG_API_URL`: HTTPS **base** URL of the actual deployed API (no `/query`). Leave unset while hosting is unavailable; replay remains usable.
- `RAG_API_KEY`: optional secret matching the backend `RAG_API_KEY`. Leave unset for public demo. Never prefix with NEXT_PUBLIC_, copy into a browser bundle, or commit it.
- `RAG_ALLOWED_ORIGINS`: optional comma-separated portfolio origins, e.g. https://www.soomro.site,https://soomro.site.

Copy `route.ts` and `golden_traces.json` together into your portfolio's `app/api/rag/`. The route accepts `POST /api/rag` with `{ "question": "...", "mode": "live" | "replay" }`. Same-origin requests from the portfolio require no CORS configuration. The proxy times out after 8 seconds, tries an exact curated replay on failure, and returns 503 honestly for other questions. Select replay explicitly to avoid the live timeout; responses retain recorded trace ID, latency, prompt/retriever version and a replay badge.

Copy-paste for a portfolio case study after the Space/backend URLs are known (use the actual deployed URL):
```tsx
<a href={demoUrl} target="_blank" rel="noopener noreferrer">
  Open Evidence Gate demo
</a>
<a href={evalArtifactUrl} target="_blank" rel="noopener noreferrer">
  Inspect evaluation report
</a>
```

Do not invoke an external paid provider behind this public route without separate authentication, budget controls, rate limiting and privacy review.
