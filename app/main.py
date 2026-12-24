import os,secrets
from pathlib import Path
from fastapi import FastAPI,Header,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from app.pipeline import Pipeline
from app.retrieval import ROOT

app=FastAPI(title="Evidence Gate | Guardrailed RAG",version="1.0.0")
origins=[x.strip() for x in os.getenv("CORS_ORIGINS","https://www.soomro.site,https://soomro.site").split(",") if x.strip() and x.strip()!="*"]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=["GET","POST"],allow_headers=["Content-Type","Authorization"],allow_credentials=False)
pipeline=Pipeline(log_path=os.getenv("TRACE_LOG","traces/requests.jsonl"))
class Query(BaseModel):
    question:str=Field(min_length=1,max_length=1000)
@app.post("/query")
def query(body:Query,authorization:str|None=Header(None)):
    key=os.getenv("RAG_API_KEY")
    if key and not secrets.compare_digest(authorization or "",f"Bearer {key}"):raise HTTPException(401,"Unauthorized")
    if not body.question.strip():raise HTTPException(422,"Question must not be blank")
    return pipeline.query(body.question.strip())
@app.get("/health")
def health():
    return {"status":"ok","prompt_version":pipeline.version,"retriever":pipeline.retriever.config,"provider":pipeline.provider}
@app.get("/eval")
def evaluation():return FileResponse(ROOT/"reports/latest_eval.json",media_type="application/json")
app.mount("/assets",StaticFiles(directory=ROOT/"app/static"),name="assets")
@app.get("/")
def home():return FileResponse(ROOT/"app/static/index.html")
@app.get("/golden_traces.json")
def traces():return FileResponse(ROOT/"app/static/golden_traces.json",media_type="application/json")
