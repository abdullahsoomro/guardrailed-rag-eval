from __future__ import annotations
import hashlib, json, math, re
from pathlib import Path
from collections import Counter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DIM = 512
VERSION = "bm25-hash512-rrf-v1"
STOP = set("a an the is are was were what why how does do did can could should would to of for in on by and or it its this that with from be as at about please explain tell me which when where use used using".split())
ALIASES = {"passwords":"password","hashes":"hash","hashing":"hash","encrypted":"encrypt","encryption":"encrypt","permissions":"permission","credentials":"credential","queries":"query","tokens":"token","backups":"backup","citations":"citation","documents":"document","answers":"answer","logs":"log","updates":"update","attacks":"attack","protects":"protect","authentication":"authenticate","mfa":"authenticate","csrf":"csrf","xss":"xss","sql":"sql"}
def words(text: str) -> list[str]:
    return [ALIASES.get(w,w) for w in re.findall(r"[a-z0-9]+", text.casefold()) if w not in STOP]
def sentences(text):
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip()) if p.strip()]
def embedding(text: str) -> np.ndarray:
    # Signed feature hashing of token and character n-grams. Dense, local, no model download.
    tokens = words(text)
    features = [(f"w:{w}",2.0) for w in tokens]
    for w in tokens:
        w = "^"+w+"$"
        features.extend((f"c:{w[i:i+3]}",0.5) for i in range(len(w)-2))
    v = np.zeros(DIM,dtype=np.float32)
    for feature,weight in features:
        digest = hashlib.blake2b(feature.encode(),digest_size=8).digest()
        idx = int.from_bytes(digest[:4],"little")%DIM
        v[idx] += weight if digest[4]&1 else -weight
    norm = np.linalg.norm(v)
    return v/norm if norm else v
def corpus():
    chunks=[]
    for path in sorted((ROOT/"data/corpus").glob("*.md")):
        raw=path.read_text(encoding="utf-8")
        for m in re.finditer(r"^## ([a-z0-9-]+):([a-z0-9-]+) \| (.+)\n([\s\S]*?)(?=^## |\Z)",raw,re.M):
            doc,chunk,title,body=m.groups()
            chunks.append(dict(doc_id=doc,chunk_id=chunk,title=title,text=body.strip()))
    if not chunks or len({cid(c) for c in chunks})!=len(chunks):
        raise ValueError("Empty corpus or duplicate identifiers")
    return chunks
def cid(c): return f"{c['doc_id']}:{c['chunk_id']}"
def signature(chunks): return hashlib.sha256(json.dumps(chunks,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def build_index():
    chunks=corpus()
    vectors=np.stack([embedding(c["title"]+" "+c["text"]) for c in chunks])
    dest=ROOT/"data/index"; dest.mkdir(parents=True,exist_ok=True)
    np.save(dest/"vectors.npy",vectors,allow_pickle=False)
    (dest/"manifest.json").write_text(json.dumps({"version":VERSION,"corpus_sha256":signature(chunks),"vectors_sha256":hashlib.sha256((dest/"vectors.npy").read_bytes()).hexdigest(),"ids":[cid(c) for c in chunks],"dimensions":DIM},indent=2)+"\n")
class Retriever:
    def __init__(self,top_k=4,rrf_k=60,min_score=.5,min_coverage=.45):
        self.chunks=corpus()
        self.top_k=top_k; self.rrf_k=rrf_k; self.min_score=min_score; self.min_coverage=min_coverage
        meta=json.loads((ROOT/"data/index/manifest.json").read_text())
        raw=ROOT/"data/index/vectors.npy"
        if meta["version"]!=VERSION or meta["corpus_sha256"]!=signature(self.chunks) or meta["ids"]!=[cid(c) for c in self.chunks] or hashlib.sha256(raw.read_bytes()).hexdigest()!=meta["vectors_sha256"]:
            raise ValueError("Stale or corrupt index; run scripts/build_index.py")
        self.vectors=np.load(raw,allow_pickle=False)
        if self.vectors.shape!=(len(self.chunks),DIM) or not np.isfinite(self.vectors).all(): raise ValueError("Invalid vector snapshot")
        self.counts=[Counter(words(c["title"]+" "+c["text"])) for c in self.chunks]
        self.lengths=[sum(c.values()) for c in self.counts];self.avg=sum(self.lengths)/len(self.lengths)
        self.df=Counter(w for count in self.counts for w in count)
    @property
    def config(self):
        return dict(version=VERSION,embedding="signed word/character n-gram hash",dimension=DIM,top_k=self.top_k,rrf_k=self.rrf_k,min_score=self.min_score,min_coverage=self.min_coverage,corpus_sha256=signature(self.chunks))
    def search(self,query):
        terms=set(words(query)); n=len(self.chunks)
        if not terms:return []
        lex=[]
        for counts,dl in zip(self.counts,self.lengths):
            score=0.
            for w in terms:
                tf=counts.get(w,0)
                if tf:score+=math.log(1+(n-self.df[w]+.5)/(self.df[w]+.5))*tf*2.5/(tf+1.5*(.25+.75*dl/self.avg))
            lex.append(score)
        dense=(self.vectors@embedding(query)).tolist()
        lr=sorted(range(n),key=lambda i:(-lex[i],cid(self.chunks[i])))
        dr=sorted(range(n),key=lambda i:(-dense[i],cid(self.chunks[i])))
        scores={i:0. for i in range(n)}
        for rank,i in enumerate(lr,1):
            if lex[i]>0:scores[i]+=1/(self.rrf_k+rank)
        for rank,i in enumerate(dr,1):
            if dense[i]>0:scores[i]+=1/(self.rrf_k+rank)
        ranked=sorted(range(n),key=lambda i:(-scores[i],cid(self.chunks[i])))[:self.top_k]
        res=[]
        for i in ranked:
            coverage=len(terms & self.counts[i].keys())/len(terms)
            relevance=.85*coverage+.15*max(0,dense[i])
            res.append({**self.chunks[i],"rrf_score":round(scores[i],6),"lexical_score":round(lex[i],5),"dense_score":round(dense[i],5),"coverage":round(coverage,5),"relevance":round(relevance,5)})
        return res
    def eligible(self,results):
        return [c for c in results if c["relevance"]>=self.min_score and c["coverage"]>=self.min_coverage]
