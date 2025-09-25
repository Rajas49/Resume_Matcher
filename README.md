# AI-Powered Resume Parser & Candidate Matcher (CrewAI + Streamlit)

## Setup
```bash
python -m venv .venv
# activate...
pip install -r requirements.txt
cp .env.example .env
# set OPENAI_API_KEY in .env
```

## Run UI
```bash
streamlit run app.py
```

## Demo query
Use: `5 AI developers with 5+ years experience in Kolkata`

Resumes go in `data/resumes/` or upload them in the UI (they'll be persisted).
