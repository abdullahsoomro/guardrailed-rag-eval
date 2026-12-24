import os,json
import httpx
def select_provider():
    name=os.getenv("LLM_PROVIDER","mock")
    if name not in {"mock","openai_compatible","hf"}:raise ValueError("Unsupported LLM_PROVIDER")
    key=os.getenv("LLM_API_KEY") if name=="openai_compatible" else os.getenv("HF_TOKEN")
    return name,key
def remote_claims(name,key,prompt,question,evidence):
    base=os.getenv("LLM_BASE_URL", "https://router.huggingface.co/v1" if name=="hf" else "")
    model=os.getenv("LLM_MODEL","")
    if not base.startswith("https://") or not model:raise ValueError("Configure HTTPS endpoint and explicit model")
    payload={"model":model,"messages":[{"role":"system","content":prompt},{"role":"user","content":json.dumps({"question":question,"evidence":evidence})}],"temperature":0,"max_tokens":300}
    with httpx.Client(timeout=10,follow_redirects=False) as client:
        r=client.post(base.rstrip("/")+"/chat/completions",headers={"Authorization":f"Bearer {key}"},json=payload)
        r.raise_for_status()
    data=r.json()
    return json.loads(data["choices"][0]["message"]["content"])["claims"],data.get("usage",{})
