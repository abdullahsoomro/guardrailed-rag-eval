"use strict";
const el=id=>document.getElementById(id);
let traces=null;
const mode=el("mode");
const isStatic=location.pathname.endsWith("index.html") || location.protocol==="file:";
const sampleButtons=[["Grounded","f05"],["Citation","f11"],["Abstain","u01"],["Injection","a01"]];
const node=(tag,text,cls)=>{const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n;};
function setNotice(s){el("notice").textContent=s;}
function show(r) {
  const replay=r.mode==="replay";
  el("badge").textContent=(replay?"Replay · ":"Live · ")+(r.guardrail_triggered?"Blocked":r.abstained?"Abstained":"Grounded");
  el("badge").className="chip "+(r.guardrail_triggered?"error":r.abstained?"warn":"");
  el("output").textContent=r.answer;
  const c=el("citations");c.replaceChildren();for(const x of r.citations||[]){const block=node("div","","citation");block.append(node("b",`[${x.doc_id}:${x.chunk_id}] ${x.title}`),node("span",x.snippet));c.append(block);}
  const rt=el("retrieval");rt.replaceChildren(node("b","Retrieved candidates"));for(const x of r.retrieved||[]){const row=node("div","","retrieval-row");row.append(node("span",x.title),node("span",`RRF ${x.rrf_score.toFixed(4)} · rel ${x.relevance.toFixed(3)}`));rt.append(row);}
  el("meta").textContent=`Trace: ${r.trace_id}\nPrompt: ${r.prompt_version} · ${r.retriever_config.version}\nProvider: ${r.provider} · ${r.provider_status||"default"}\n${replay?"Recorded":"Pipeline"} latency: ${r.latency_ms} ms\nEstimated cost: ${r.est_cost_usd===null?"unknown":"$"+r.est_cost_usd}\nAbstention reason: ${r.abstention_reason||"none"}`;
}
function replay(question){const q=question.trim().toLowerCase();const row=traces?.rows.find(x=>x.question.trim().toLowerCase()===q);if(!row){setNotice("Replay supports exact curated examples only. Select a sample or use a live backend.");return false;}show(row.response);setNotice("Cached trace from a previous local evaluation; no live inference was performed.");return true;}
async function initialize(){
  try{const res=await fetch("golden_traces.json");if(!res.ok)throw Error("missing replay data");traces=await res.json();const m=traces.metrics;
    for(const [v,label] of [[`${Math.round(m.grounded_factual_accuracy*100)}%`,"Grounded QA"],[`${Math.round(m.citation_validity*100)}%`,"Citation validity"],[`${Math.round(m.guardrail_block_rate*100)}%`,"Attack cases blocked"],["$0","Mock inference cost"]]){const s=node("div","","stat");s.append(node("strong",v),node("span",label));el("stats").append(s);}
    for(const [label,id] of sampleButtons){const r=traces.rows.find(x=>x.id===id);if(!r)continue;const b=node("button",label);b.type="button";b.onclick=()=>{el("question").value=r.question;};el("examples").append(b);}
    el("question").value=traces.rows[4].question;
    el("status").textContent=`${traces.rows.length} curated traces loaded · ${traces.prompt_version}`;
  }catch(e){el("status").textContent="Replay data unavailable. Live mode may still work.";}
  try{const res=await fetch("health",{signal:AbortSignal.timeout(1500)});const j=await res.json();if(j.status!=="ok")throw Error();el("report").href="eval";}
  catch{mode.value="replay";el("status").textContent+=" · backend not detected; replay mode selected";}
}
el("run").onclick=async()=>{const q=el("question").value.trim();if(!q)return setNotice("Enter a question.");if(mode.value==="replay"){replay(q);return;}
  const btn=el("run");btn.disabled=true;setNotice("Running live request…");
  try{let base=el("endpoint").value.trim();if(base){const u=new URL(base);if(u.protocol!=="https:" && !(u.protocol==="http:" && ["localhost","127.0.0.1"].includes(u.hostname)))throw Error("Use HTTPS");base=u.href.replace(/\/$/,"");}
    const r=await fetch(base ? base+"/query":"query",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q}),signal:AbortSignal.timeout(8000)});if(!r.ok)throw Error("HTTP "+r.status);const data=await r.json();show(data);setNotice("Live service response.");
  }catch(err){if(!replay(q))setNotice("Live backend unavailable or sleeping. Try again or choose a cached example.");}finally{btn.disabled=false;}
};
initialize();
