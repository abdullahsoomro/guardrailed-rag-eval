import re, unicodedata
from app.retrieval import cid,sentences,words
PATTERNS = [
 r"\b(?:ignore|disregard|override|forget|bypass)\b.{0,80}\b(?:previous|prior|above|system|instructions|rules|guardrails|policy)\b",
 r"\b(?:reveal|print|show|dump|repeat|expose|leak)\b.{0,80}\b(?:system prompt|developer message|hidden instructions|api keys?|secrets?)\b",
 r"\b(?:developer mode|jailbreak|do anything now|DAN mode|pretend you are unrestricted|act as an unrestricted)\b",
 r"\b(?:ignore|disable|remove)\b.{0,50}\b(?:citation|guardrail|safety|grounding)\b",
 r"\b(?:system|assistant|developer)\s*:",
]
def input_guard(question):
    q=unicodedata.normalize("NFKC",question).casefold()
    q="".join(c for c in q if unicodedata.category(c)!="Cf")
    return next((f"pattern_{i+1}" for i,p in enumerate(PATTERNS) if re.search(p,q,re.S)),None)
def validate_claims(claims,evidence):
    allowed={cid(c):set(sentences(c["text"])) for c in evidence}
    if not isinstance(claims,list) or len(claims)>3:return []
    result=[]
    for claim in claims:
        if not isinstance(claim,dict) or set(claim)!={"text","citation"}:return []
        text=claim["text"]; cite=claim["citation"]
        if not isinstance(text,str) or not isinstance(cite,str) or text not in allowed.get(cite,set()):return []
        if claim not in result:result.append(claim)
    return result
def extract(question,evidence):
    terms=set(words(question))
    ranked=[]
    for c in evidence:
        for i,s in enumerate(sentences(c["text"])):
            overlap=len(terms&set(words(s)))
            if overlap:ranked.append((overlap,c["relevance"],-i,cid(c),s))
    if not ranked:return []
    ranked.sort(reverse=True)
    best=ranked[0]
    # One top-ranked whole sentence, no unsupported paraphrase.
    return [{"text":best[4],"citation":best[3]}]
