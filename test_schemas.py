from src.schemas import Requirement, CandidateProfile, MatchResult, PipelineOutput

# 1. Create a sample requirement
req = Requirement(
    role="AI Developer",
    min_experience=3,
    location="Kolkata",
    count=2,
    skills=["python", "machine learning"]
)

# 2. Create two candidate profiles
candidate1 = CandidateProfile(
    id="c1",
    name="Asha Sen",
    email="asha@example.com",
    location="Kolkata",
    experience=4.5,
    skills=["python", "ml", "sql"],
    education="B.Tech in Computer Science",
    source_path="data/resumes/asha_sen.txt",
    raw_text="Experienced AI developer with background in ML and SQL..."
)

candidate2 = CandidateProfile(
    id="c2",
    name="Rahul Verma",
    email="rahul@example.com",
    location="Bangalore",
    experience=2,
    skills=["python", "nlp"],
    education="M.Tech in AI",
    source_path="data/resumes/rahul_verma.txt",
    raw_text="Worked on NLP models, Python projects..."
)

# 3. Wrap them in MatchResults
match1 = MatchResult(candidate=candidate1, score=0.92)
match2 = MatchResult(candidate=candidate2, score=0.75)

# 4. Build PipelineOutput (final result object)
output = PipelineOutput(
    requirement=req,
    top_matches=[match1, match2],
    summaries={
        "c1": "Asha has 4.5 years of experience in ML and SQL, suitable for AI dev role.",
        "c2": "Rahul has 2 years experience, strong in NLP and Python, less than required."
    },
    relaxations=["lowered experience from 5 to 3 years"]
)

# 5. Print outputs in JSON format
print(output.model_dump_json(indent=2))

