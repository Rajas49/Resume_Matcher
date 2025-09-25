from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class Requirement(BaseModel):
    role: Optional[str] = None
    min_experience: Optional[float] = None
    location: Optional[str] = None
    count: int = 5
    skills: List[str] = Field(default_factory=list)   # safer than = []

class CandidateProfile(BaseModel):
    id: str
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    experience: Optional[float] = None
    skills: List[str] = Field(default_factory=list)   # safer than = []
    education: Optional[str] = None
    source_path: Optional[str] = None
    raw_text: str = ""

class MatchResult(BaseModel):
    candidate: CandidateProfile
    score: float

class PipelineOutput(BaseModel):
    requirement: Requirement
    top_matches: List[MatchResult]
    summaries: Dict[str, str] = Field(default_factory=dict)  # safer than = {}
    relaxations: List[str] = Field(default_factory=list)     # safer than = []
