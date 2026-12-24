import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.retrieval import build_index
if __name__=="__main__":
    build_index()
    print("Built deterministic local NumPy snapshot")
