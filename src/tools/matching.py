from typing import List, Tuple, Dict
from src.schemas import Requirement, CandidateProfile, MatchResult

def hard_pass(c: CandidateProfile, r: Requirement) -> bool:
    if r.location and c.location:
        if r.location.lower() != c.location.lower():
            return False
    if r.min_experience is not None and c.experience is not None:
        if c.experience < r.min_experience:
            return False
    return True

def relax_requirements(r: Requirement, step: int) -> Tuple[Requirement, str]:
    note = ""
    r2 = r.model_copy(deep=True)
    if step == 1 and r2.min_experience:
        r2.min_experience = max(0, r2.min_experience - 1)
        note = "Relaxed min_experience by -1 year"
    elif step == 2 and r2.location:
        r2.location = None
        note = "Dropped hard location filter"
    else:
        note = "No further relaxations"
    return r2, note

def combine_scores(semantic: float, soft: float) -> float:
    return 0.6 * semantic + 0.4 * soft

def soft_score(c: CandidateProfile, r: Requirement) -> float:
    txt = (c.raw_text or "").lower()
    score = 0.0
    if r.role and r.role.lower() in txt:
        score += 0.4
    if r.skills:
        hits = sum(1 for s in r.skills if s.lower() in txt)
        score += min(0.6, hits * 0.1)
    return min(1.0, score)
