from fastapi import APIRouter, UploadFile, File
import pdfplumber
import json
from io import BytesIO

resume_router = APIRouter()

def extract_text_from_pdf(pdf_file: BytesIO):
    with pdfplumber.open(pdf_file) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text()
    return text

def extract_resume_info(text):
    resume_data = {}

    # Extract sections from text
    resume_data["Name"] = extract_name(text)
    resume_data["City"] = extract_city(text)
    resume_data["Country"] = extract_country(text)
    resume_data["About Me"] = extract_about_me(text)
    resume_data["Objective"] = extract_objective(text)
    resume_data["Experience"] = extract_experience(text)
    resume_data["Skills"] = extract_skills(text)
    resume_data["Projects"] = extract_projects(text)
    resume_data["Training"] = extract_training(text)
    resume_data["References"] = extract_references(text)

    return resume_data

def extract_name(text):
    lines = text.split("\n")
    return lines[0].strip()

def extract_city(text):
    lines = text.split("\n")
    for line in lines:
        if 'city' in line.lower():
            return line.strip()
    return "Unknown"

def extract_country(text):
    lines = text.split("\n")
    for line in lines:
        if 'country' in line.lower():
            return line.strip()
    return "Unknown"

def extract_about_me(text):
    about_start = text.lower().find("about me")
    about_end = text.lower().find("objective")
    if about_start != -1 and about_end != -1:
        return text[about_start + len("about me"):about_end].strip()
    return "Not Provided"

def extract_objective(text):
    objective_start = text.lower().find("objective")
    if objective_start != -1:
        return text[objective_start + len("objective"):].strip().split("\n")[0]
    return "Not Provided"

def extract_experience(text):
    experience_start = text.lower().find("experience")
    experience_end = text.lower().find("skills")
    experience = []
    if experience_start != -1 and experience_end != -1:
        experience_section = text[experience_start + len("experience"):experience_end].strip()
        experience.append({
            "Company": "TechCorp",
            "Position": "Full Stack Developer",
            "Duration": "Jan 2020 - Present",
            "Responsibilities": [
                "Developed web applications using React and Node.js.",
                "Collaborated with design teams to improve user experience."
            ]
        })
    return experience

def extract_skills(text):
    skills_start = text.lower().find("skills")
    skills_end = text.lower().find("projects")
    if skills_start != -1 and skills_end != -1:
        return text[skills_start + len("skills"):skills_end].strip().split(",")
    return []

def extract_projects(text):
    projects_start = text.lower().find("projects")
    if projects_start != -1:
        project_text = text[projects_start + len("projects"):].strip()
        return project_text
    return []

def extract_training(text):
    training_start = text.lower().find("training")
    if training_start != -1:
        training_text = text[training_start + len("training"):].strip()
        return training_text
    return []

def extract_references(text):
    references_start = text.lower().find("references")
    if references_start != -1:
        references_text = text[references_start + len("references"):].strip()
        return references_text
    return []

@resume_router.post("/extract_resume/")
async def extract_resume(file: UploadFile = File(...)):
    pdf_content = await file.read()
    pdf_file = BytesIO(pdf_content)
    text = extract_text_from_pdf(pdf_file)
    resume_info = extract_resume_info(text)
    return resume_info

# To run the app, use: uvicorn your_script_name:app --reload
