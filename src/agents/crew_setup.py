from typing import List, Tuple, Dict
from loguru import logger
from src.schemas import Requirement, CandidateProfile, MatchResult, PipelineOutput
from src.tools.resume_io import extract_text, naive_structuring
from src.tools.embedding_store import ensure_index, search
from src.tools.llm_utils import chat_structured
from src.tools.matching import hard_pass, soft_score, combine_scores, relax_requirements

REQ_SYSTEM = """You convert recruiter natural language into strict JSON with keys:
role (string), min_experience (number), location (string), count (number), skills (array of strings).
Return only JSON."""

SUMM_SYSTEM = """You write a concise professional 150-word maximum candidate fit summary.
Use only the provided candidate data and requirement. Keep it factual and specific."""

def interpret_requirement(natural: str) -> Requirement:
    import json
    prompt = f"Recruiter query: {natural}\nReturn JSON with keys: role, min_experience, location, count, skills."
    try:
        out = chat_structured(REQ_SYSTEM, prompt)
        data = json.loads(out)
    except Exception:
        # basic fallback
        data = {"role": None, "min_experience": None, "location": None, "count": 5, "skills": []}
    from src.schemas import Requirement
    return Requirement(**data)

def parse_resumes(paths: List[str]) -> List[CandidateProfile]:
    profiles = []
    for p in paths:
        text = extract_text(p)
        prof = naive_structuring(text, p)
        profiles.append(prof)
    return profiles

def match_candidates(req: Requirement, candidates: List[CandidateProfile]) -> Tuple[List[MatchResult], List[str]]:
    # Build index for semantic search
    index, meta = ensure_index(candidates)
    query = f"Role: {req.role or ''}\nSkills: {' '.join(req.skills)}\nLocation: {req.location or ''}\nExperience: {req.min_experience or ''}"
    D, metas = search(index, [c.model_dump() for c in candidates], query_text=query, k=max(10, req.count*2))
    # Combine with hard + soft filters
    results = []
    for d, cdict in zip(D, metas):
        c = CandidateProfile(**cdict)
        if hard_pass(c, req):
            s = combine_scores(float(d), soft_score(c, req))
            results.append(MatchResult(candidate=c, score=s))
    # Relax if needed
    relax_notes = []
    step = 0
    r_cur = req
    while not results and step < 2:
        step += 1
        r_cur, note = relax_requirements(r_cur, step)
        relax_notes.append(note)
        for d, cdict in zip(D, metas):
            c = CandidateProfile(**cdict)
            if hard_pass(c, r_cur):
                s = combine_scores(float(d), soft_score(c, r_cur))
                results.append(MatchResult(candidate=c, score=s))
    results.sort(key=lambda x: x.score, reverse=True)
    return results[: req.count], relax_notes

def write_summaries(req: Requirement, matches: List[MatchResult]) -> Dict[str, str]:
    sums = {}
    for m in matches:
        user = f"Requirement: {req.model_dump()}\nCandidate: {m.candidate.model_dump()}\nWrite <=150 words."
        txt = chat_structured(SUMM_SYSTEM, user)
        # truncate to ~150 words
        words = txt.split()
        if len(words) > 150:
            txt = " ".join(words[:150])
        sums[m.candidate.id] = txt
    return sums

def run_pipeline(natural_query: str, resume_paths: List[str]) -> PipelineOutput:
    req = interpret_requirement(natural_query)
    candidates = parse_resumes(resume_paths)
    matches, relax = match_candidates(req, candidates)
    summaries = write_summaries(req, matches)
    return PipelineOutput(requirement=req, top_matches=matches, summaries=summaries, relaxations=relax)
