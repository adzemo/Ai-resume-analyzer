import pandas as pd
import os
import ast
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Resume
from .skills import SKILLS_DB
from difflib import SequenceMatcher

import PyPDF2
import docx
import re


# -------------------------------
# LOAD CSV
# -------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv_path = os.path.join(BASE_DIR, 'all_job_post.csv')
job_data = pd.read_csv(csv_path)
#--------------------------------
def is_similar(a, b, threshold=0.75):
    return SequenceMatcher(None, a, b).ratio() > threshold

# -------------------------------
# GET JOB SKILLS
# -------------------------------
def get_job_skills(job_title):
    job = job_data[job_data['job_title'] == job_title]

    if job.empty:
        return []

    skills_string = job.iloc[0]['job_skill_set']
    skills_list = ast.literal_eval(skills_string)

    return [skill.lower() for skill in skills_list]


# -------------------------------
# EXTRACT TEXT
# -------------------------------
def extract_text(file_path):
    text = ""

    if file_path.endswith(".pdf"):
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text

    elif file_path.endswith(".docx"):
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text

    return text.lower()


# -------------------------------
# EXTRACT SKILLS
# -------------------------------
def extract_skills(text):
    detected_skills = []
    text = text.lower()

    for skill in SKILLS_DB:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, text):
            detected_skills.append(skill.lower())

    return detected_skills


# -------------------------------
# FEEDBACK FUNCTION (NOT API)
# -------------------------------
def generate_feedback(score, missing):
    if score > 70:
        return "Strong alignment with job requirements."

    elif score > 40:
        return f"Good foundation, but consider adding skills like {', '.join(missing[:3])}."

    else:
        return "Resume needs improvement. Add more relevant job-specific skills."


# -------------------------------
# MAIN UPLOAD API
# -------------------------------
@api_view(['POST'])
def upload_resume(request):

    file = request.FILES.get('file')
    job_title = request.data.get('job_title')

    if not file:
        return Response({"error": "No file uploaded"})

    resume = Resume.objects.create(file=file)

    extracted_text = extract_text(resume.file.path)
    resume_skills = extract_skills(extracted_text)

    # If job title provided → use it
    if job_title:

        job_skills = get_job_skills(job_title)

        matched = [skill for skill in job_skills if skill in resume_skills]
        missing = [skill for skill in job_skills if skill not in resume_skills]

        score = round((len(matched) / len(job_skills)) * 100) if job_skills else 0

        best_job = job_title

    # If job title NOT provided → auto detect best job
    else:

        best_score = 0
        best_job = None
        best_missing = []
        best_matched = []

        for title in job_data['job_title'].unique():

            job_skills = get_job_skills(title)

            if not job_skills:
                continue

            matched = [skill for skill in job_skills if skill in resume_skills]
            score = (len(matched) / len(job_skills)) * 100

            if score > best_score:
                best_score = score
                best_job = title
                best_missing = [skill for skill in job_skills if skill not in resume_skills]
                best_matched = matched

        score = round(best_score)
        missing = best_missing
        matched = best_matched

    # Feedback logic
    if score > 70:
        feedback = f"You are strongly aligned with the role of {best_job}. Your profile matches most required skills."
    elif score > 40:
        feedback = f"You partially match {best_job}. Strengthen skills like {', '.join(missing[:3])}."
    else:
        feedback = f"You currently have limited alignment for {best_job}. Consider building foundational skills."

    return Response({
        "best_job": best_job,
        "resume_skills": resume_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "score": score,
        "feedback": feedback
    })


# -------------------------------
# GET ALL JOB TITLES
# -------------------------------
@api_view(['GET'])
def get_job_titles(request):
    titles = job_data['job_title'].unique().tolist()
    return Response(titles)


@api_view(['POST'])
def upload_resume(request):

    file = request.FILES.get('file')
    job_title = request.data.get('job_title')

    if not file:
        return Response({"error": "No file uploaded"})

    resume = Resume.objects.create(file=file)

    extracted_text = extract_text(resume.file.path)
    resume_skills = extract_skills(extracted_text)

    # AUTO DETECTION
    best_score = 0
    best_job = None
    best_missing = []
    best_matched = []

    for title in job_data['job_title'].unique():

        job_skills = get_job_skills(title)

        if not job_skills:
            continue

        matched = [skill for skill in job_skills if skill in resume_skills]
        score = (len(matched) / len(job_skills)) * 100

        if score > best_score:
            best_score = score
            best_job = title
            best_missing = [skill for skill in job_skills if skill not in resume_skills]
            best_matched = matched

    return Response({
        "best_job": best_job,
        "resume_skills": resume_skills,
        "matched_skills": best_matched,
        "missing_skills": best_missing,
        "score": round(best_score),
        "feedback": f"Your profile best matches the role of {best_job}."
    })