
import re
import pandas as pd

from pathlib import Path
from pypdf import PdfReader
from docx import Document


# Locate the internship dataset
PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_FOLDER / "internship_final.xlsx"


# Extract text from PDF and DOCX resumes
def extract_resume_text(file):

    filename = file.filename.lower()

    if filename.endswith(".pdf"):

        reader = PdfReader(file.stream)

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    elif filename.endswith(".docx"):

        document = Document(file.stream)

        text = "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

        return text

    else:
        raise ValueError("Please upload a PDF or DOCX resume.")


# Extract skills using the internship dataset
def extract_skills(resume_text):

    df = pd.read_excel(DATASET_PATH)

    # Get all skills available in the internship dataset
    all_skills = (
        df["Skills"]
        .dropna()
        .astype(str)
        .str.split("|")
        .explode()
        .str.strip()
        .unique()
    )

    # Match resume text against available skills
    found_skills = []

    for skill in all_skills:

        if not skill:
            continue

        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, resume_text, re.IGNORECASE):
            found_skills.append(skill)

    return sorted(set(found_skills), key=str.lower)


# Complete resume processing
def process_resume(file):

    resume_text = extract_resume_text(file)

    if not resume_text.strip():
        raise ValueError(
            "No readable text found. Please upload a text-based PDF or DOCX."
        )

    skills = extract_skills(resume_text)

    return resume_text, skills
