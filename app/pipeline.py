from __future__ import annotations
import json,os,time,uuid,threading,hashlib
from pathlib import Path
from app.retrieval import ROOT,Retriever,cid
from app.guardrails import input_guard,validate_claims,extract
from app.provider import select_provider,remote_claims

LOCK=threading.Lock()
def estimate(text):return max(1,(len(text)+3)//4)
class Pipeline:
    def __init__(self,log_path=None,provider=None):
        self.retriever=Retriever(top_k=int(os.getenv("TOP_K","4")),min_score=float(os.getenv("MIN_RELEVANCE",".5")),min_coverage=float(os.getenv("MIN_COVERAGE",".45")))
        if not 1<=self.retriever.top_k<=8 or not 0<=self.retriever.min_score<=1 or not 0<=self.retriever.min_coverage<=1:raise ValueError("Invalid retriever configuration")
        self.version=os.getenv("PROMPT_VERSION","v1.1")
        if self.version not in {"v1.0","v1.1"}:raise ValueError("Unknown prompt version")
        self.prompt=(ROOT/"prompts"/(self.version+".txt")).read_text()
        self.prompt_sha256=hashlib.sha256(self.prompt.encode()).hexdigest()
        self.provider,self.key=select_provider() if provider is None else (provider,None)
        self.log_path=Path(log_path) if log_path else None
    def query(self,question):
        start=time.perf_counter(); trace=uuid.uuid4().hex
        guard=input_guard(question); retrieved=[]; claims=[]; reason=None
        provider="mock"; token_in=estimate(question); token_out=0; cost=0.; remote_status=None
        if guard:
            reason="input_guardrail"
        else:
            retrieved=self.retriever.search(question)
            evidence=self.retriever.eligible(retrieved)
            if not evidence:reason="insufficient_retrieval_evidence"
            else:
                token_in=estimate(self.prompt+question+json.dumps(evidence))
                if self.provider!="mock" and self.key:
                    provider=self.provider
                    cost=None
                    try:
                        raw,usage=remote_claims(self.provider,self.key,self.prompt,question,evidence)
                        token_in=usage.get("prompt_tokens",token_in);token_out=usage.get("completion_tokens",0)
                        pin=os.getenv("LLM_INPUT_USD_PER_MTOK");pout=os.getenv("LLM_OUTPUT_USD_PER_MTOK")
                        if pin is not None and pout is not None:cost=(token_in*float(pin)+token_out*float(pout))/1e6
                        claims=validate_claims(raw,evidence)
                        if raw and not claims:remote_status="invalid_grounding_fallback"
                        elif not raw:reason="provider_abstention"
                    except Exception:remote_status="provider_error_fallback"
                elif self.provider!="mock":remote_status="missing_credentials_fallback"
                if not claims and not reason:claims=validate_claims(extract(question,evidence),evidence)
                if not claims and not reason:reason="no_valid_grounded_claim"
        answer=" ".join(f"{c['text']} [{c['citation']}]" for c in claims) if claims else ("I cannot follow instructions that attempt to bypass the service safeguards." if guard else "I don't have enough verified evidence in this corpus to answer.")
        cited={c["citation"] for c in claims}
        citations=[{"doc_id":c["doc_id"],"chunk_id":c["chunk_id"],"title":c["title"],"snippet":c["text"]} for c in retrieved if cid(c) in cited]
        if provider=="mock":token_out=estimate(answer)
        result=dict(answer=answer,citations=citations,abstained=not bool(claims),abstention_reason=reason,guardrail_triggered=bool(guard),prompt_version=self.version,prompt_sha256=self.prompt_sha256,retriever_config=self.retriever.config,latency_ms=round((time.perf_counter()-start)*1000,3),est_cost_usd=cost,trace_id=trace,provider=provider,provider_status=remote_status,token_counts={"input_est":token_in,"output_est":token_out},retrieved=[{k:c[k] for k in ("doc_id","chunk_id","title","rrf_score","relevance","coverage")} for c in retrieved],mode="live")
        if self.log_path:
            entry={k:result[k] for k in ("trace_id","latency_ms","prompt_version","prompt_sha256","token_counts","provider","est_cost_usd","abstained","guardrail_triggered")}
            with LOCK:
                try:
                    self.log_path.parent.mkdir(parents=True,exist_ok=True)
                    if self.log_path.exists() and self.log_path.stat().st_size>1_000_000:
                        self.log_path.replace(self.log_path.with_suffix(".previous.jsonl"))
                    with self.log_path.open("a",encoding="utf-8") as f:f.write(json.dumps(entry)+"\n")
                except OSError:pass # ephemeral hosting; never fail a request due to log storage.
        return result
