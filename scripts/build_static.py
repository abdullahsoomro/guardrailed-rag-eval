"""Make a self-contained Static Space or static website folder."""
from pathlib import Path
import shutil
R=Path(__file__).resolve().parents[1]
S=R/"space_static"
for folder in ["assets","reports"]:(S/folder).mkdir(parents=True,exist_ok=True)
for name in ["index.html","golden_traces.json"]:shutil.copyfile(R/"app/static"/name,S/name)
# Prefill the public API only in the hosted static build; keep FastAPI same-origin.
index = S / "index.html"
index.write_text(index.read_text().replace('placeholder="https://your-space.hf.space" autocomplete="off"', 'placeholder="https://guardrailed-rag-eval.onrender.com" value="https://guardrailed-rag-eval.onrender.com" autocomplete="off"'))
for name in ["style.css","app.js"]:shutil.copyfile(R/"app/static"/name,S/"assets"/name)
for name in ["latest_eval.json","latest_eval.md"]:shutil.copyfile(R/"reports"/name,S/"reports"/name)
(S/"README.md").write_text("---\ntitle: Evidence Gate\nemoji: 🛡️\ncolorFrom: blue\ncolorTo: green\nsdk: static\napp_file: index.html\npinned: false\n---\n# Evidence Gate — Offline evaluation replay\n\nPublic curated traces; no backend or inference required. Set an HTTPS CORS-enabled API URL to switch to live mode. Cached traces are explicitly labeled; unlisted questions require a backend.\n")
print("Static package built")
