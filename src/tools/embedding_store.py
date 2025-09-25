import os, json
from typing import List, Tuple
import faiss
import numpy as np
from src.schemas import CandidateProfile
from src.tools.llm_utils import embed_texts

INDEX_DIR = "data/index"
META_PATH = os.path.join(INDEX_DIR, "meta.json")

def _ensure_dir():
    os.makedirs(INDEX_DIR, exist_ok=True)

def _normalize(mat: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(mat, axis=1, keepdims=True) + 1e-12
    return mat / norms

def build_index(candidates: List[CandidateProfile]) -> Tuple[faiss.Index, List[dict]]:
    _ensure_dir()
    corpus = [f"{c.raw_text}\nSkills: {' '.join(c.skills)}\nLocation: {c.location or ''}" for c in candidates]
    embs = np.array(embed_texts(corpus), dtype="float32")
    embs = _normalize(embs)
    index = faiss.IndexFlatIP(embs.shape[1])
    index.add(embs)
    meta = [c.model_dump() for c in candidates]
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    return index, meta

def ensure_index(candidates: List[CandidateProfile]) -> Tuple[faiss.Index, List[dict]]:
    # Always rebuild for simplicity
    return build_index(candidates)

def search(index: faiss.Index, meta: List[dict], query_text: str, k: int = 10):
    import numpy as np
    q = np.array(embed_texts([query_text]), dtype="float32")
    q = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-12)
    D, I = index.search(q, k)
    return D[0], [meta[i] for i in I[0]]
