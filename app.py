import os, glob
import streamlit as st
from dotenv import load_dotenv
from src.agents.crew_setup import run_pipeline

load_dotenv()

st.set_page_config(page_title="Resume Matcher (CrewAI)", layout="wide")
st.title("AI-Powered Resume Parser & Candidate Matcher")

with st.sidebar:
    st.subheader("Configuration")
    openai_key = os.getenv("OPENAI_API_KEY", "")
    if not openai_key:
        st.error("Set OPENAI_API_KEY in .env")
    st.write("Resumes folder: `data/resumes/`")

query = st.text_input("Enter recruiter requirement", "5 AI developers with 5+ years experience in Kolkata")
uploads = st.file_uploader("Upload resumes (PDF/TXT)", type=["pdf","txt"], accept_multiple_files=True)

# Persist uploads
save_dir = "data/resumes"
os.makedirs(save_dir, exist_ok=True)
if uploads:
    for f in uploads:
        dst = os.path.join(save_dir, f.name)
        with open(dst, "wb") as out:
            out.write(f.read())
    st.success(f"Saved {len(uploads)} file(s) to {save_dir}")

if st.button("Run Matching"):
    paths = glob.glob(os.path.join(save_dir, "*"))
    if not paths:
        st.warning("No resumes found in data/resumes/. Upload some files first.")
    else:
        with st.spinner("Running pipeline..."):
            result = run_pipeline(query, paths)
        st.subheader("Requirement")
        st.json(result.requirement.model_dump())

        if result.relaxations:
            st.info("Relaxations applied: " + " | ".join(result.relaxations))

        st.subheader("Top Matches")
        for m in result.top_matches:
            with st.expander(f"{m.candidate.name or 'Unknown'} — Score: {m.score:.3f}"):
                cols = st.columns([1,2])
                with cols[0]:
                    st.write(f"Location: {m.candidate.location or 'Unknown'}")
                    st.write(f"Experience: {m.candidate.experience or 'Unknown'} years")
                    st.write(f"Skills: {', '.join(m.candidate.skills[:12])}")
                    if m.candidate.source_path and os.path.exists(m.candidate.source_path):
                        with open(m.candidate.source_path, 'rb') as fh:
                            st.download_button("Download resume", data=fh.read(), file_name=os.path.basename(m.candidate.source_path))
                with cols[1]:
                    st.write(result.summaries.get(m.candidate.id, ""))
