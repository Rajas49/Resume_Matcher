import os, io, re
from loguru import logger
import pdfplumber
import fitz  # PyMuPDF
import pytesseract
from PIL import Image

TESSERACT_PATH = os.getenv("TESSERACT_PATH")

if TESSERACT_PATH and os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

def extract_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in [".pdf"]:
        try:
            # First try pdfplumber
            text = ""
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
            if text.strip():
                return text
            # Fallback to OCR via PyMuPDF raster + pytesseract
            logger.warning("Empty PDF text, using OCR fallback for {}", path)
            doc = fitz.open(path)
            ocr_text = []
            for page in doc:
                pix = page.get_pixmap(dpi=200)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                ocr_text.append(pytesseract.image_to_string(img))
            return "\n".join(ocr_text)
        except Exception as e:
            logger.exception("PDF parse failed {}: {}", path, e)
            return ""
    elif ext in [".txt"]:
        try:
            return open(path, "r", encoding="utf-8", errors="ignore").read()
        except Exception:
            return ""
    else:
        # other formats could be added (docx, etc.)
        try:
            return open(path, "r", encoding="utf-8", errors="ignore").read()
        except Exception:
            return ""

def naive_structuring(text: str, source_path: str):
    # Very lightweight regex-based extraction as a baseline
    import uuid, math
    name = None
    email = None
    phone = None
    location = None
    education = None
    skills = []

    m = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    if m: email = m.group(0)

    m = re.search(r"(?:\+\d{1,3}[- ]?)?\d{10}", text)
    if m: phone = m.group(0)

    for loc_key in ["Kolkata","Bengaluru","Bangalore","Hyderabad","Pune","Delhi","Mumbai","Chennai"]:
        if loc_key.lower() in text.lower():
            location = loc_key
            break

    # crude name: first non-empty line
    for line in text.splitlines():
        t = line.strip()
        if t and len(t.split())<=4 and "@" not in t and "phone" not in t.lower():
            name = t
            break

    # skills list from section keyword
    skill_match = re.search(r"skills?\s*\n([\s\S]{0,300})", text, flags=re.I)
    if skill_match:
        blob = skill_match.group(1)
        parts = re.split(r"[\n,•|-]+", blob)
        skills = [p.strip() for p in parts if 1<=len(p.strip())<=30][:30]

    # experience heuristic: find years patterns
    exp = None
    m = re.search(r"(\d+)\+?\s*years?", text, flags=re.I)
    if m:
        exp = float(m.group(1))

    from src.schemas import CandidateProfile
    return CandidateProfile(
        id=str(uuid.uuid4()),
        name=name,
        email=email,
        phone=phone,
        location=location,
        experience=exp,
        skills=skills,
        education=education,
        source_path=source_path,
        raw_text=text[:5000]
    )
