// Copy to app/api/rag/route.ts in the Next.js App Router project.
// Copy golden_traces.json into the same folder; never include API keys.
import { NextResponse } from "next/server";
import golden from "./golden_traces.json";

export const runtime = "nodejs";
export const maxDuration = 15;
const cors = { "Cache-Control": "no-store", "Vary": "Origin" };
function headers(request: Request) {
  const origin = request.headers.get("origin");
  const allowed = (process.env.RAG_ALLOWED_ORIGINS || "https://www.soomro.site,https://soomro.site").split(",").map(x => x.trim());
  return origin && allowed.includes(origin) ? { ...cors, "Access-Control-Allow-Origin": origin, "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type" } : cors;
}
export function OPTIONS(request: Request) {
  return new Response(null, { status: 204, headers: headers(request) });
}
export async function POST(request: Request) {
  const h = headers(request);
  const json = (data: unknown, status=200) => NextResponse.json(data, { status, headers: h });
  let question: string, replayOnly = false;
  try {
    const text = await request.text();
    if (text.length > 5000) return json({ error:"Request too large" },413);
    const body = JSON.parse(text);
    if (typeof body.question !== "string" || !(body.question = body.question.trim()) || body.question.length > 1000) return json({error:"Question must contain 1–1000 characters"},422);
    question = body.question;
    replayOnly = body.mode === "replay";
  } catch { return json({ error:"Invalid JSON" },400); }
  const replay = () => {
    const stored = golden.rows.find(x => x.question.trim().toLowerCase() === question.toLowerCase());
    return stored ? json({ ...stored.response, mode:"replay", notice:"Cached curated evaluation trace; not live inference" }) : json({ error:"Live service unavailable; choose a curated replay question", mode:"unavailable" },503);
  };
  if (replayOnly || !process.env.RAG_API_URL) return replay();
  try {
    const base = new URL(process.env.RAG_API_URL);
    if (base.protocol !== "https:" || base.username || base.password) throw Error("HTTPS backend required");
    const target = base.href.replace(/\/$/,"") + "/query";
    const secret = process.env.RAG_API_KEY;
    const response = await fetch(target,{
      method:"POST", headers:{ "Content-Type":"application/json", ...(secret ? { Authorization:"Bearer "+secret } : {}) },
      body:JSON.stringify({question}), cache:"no-store", redirect:"error", signal:AbortSignal.timeout(8000)
    });
    if (!response.ok) return replay();
    const data = await response.json();
    if (typeof data.answer !== "string" || typeof data.abstained !== "boolean" || !Array.isArray(data.citations)) return replay();
    return json({...data, mode:"live"});
  }catch { return replay(); }
}
