from fastapi import HTTPException
import pdfplumber
import os
import json
import re
import openai
import requests
from io import BytesIO
from typing import Optional, Dict, Any
from dotenv import load_dotenv


load_dotenv(override=True) 
# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


# Initialize OpenAI client
openai.api_key = OPENAI_API_KEY

def extract_text_from_resume(pdf_file: BytesIO) -> str:
    """Extract text from PDF using pdfplumber"""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            text = "\n".join(page.extract_text() for page in pdf.pages if page.extract_text())
            if not text.strip():
                raise ValueError("No text could be extracted from PDF")
            return text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"PDF processing failed: {str(e)}")
def normalize_resume_json(data: dict) -> dict:
    """Ensure missing fields are null or empty list as appropriate."""
    # Define expected fields and their types
    expected = {
        "summary": None,
        "name": None,
        "Date Of Birth": None,
        "email": None,
        "git-hub": None,
        "phone": None,
        "address": {
            "street": None,
            "city": None,
            "state": None,
            "postal_code": None,
            "country": None
        },
        "linkedIn": None,
        "technical_skills": [],
        "soft_skills": [],
        "projects": [],
        "education": [],
        "experience": [],
        "languages": [],
        "certifications": [],
        "training": []
    }

    def fill_defaults(obj, template):
        for k, v in template.items():
            if k not in obj or obj[k] in ("N/A", "NA", "", None):
                obj[k] = [] if isinstance(v, list) else (None if v is None or isinstance(v, dict) else v)
            elif isinstance(v, dict):
                obj[k] = fill_defaults(obj.get(k, {}), v)
        return obj

    return fill_defaults(data, expected)
async def parse_resume_with_openAI(text: str) -> Dict[str, Any]:
    """Send resume text to OpenAI API for structured extraction."""
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }

    # Define the max token limit based on your available credits
    MAX_TOKENS = 2000

    # OpenAI Chat API endpoint
    url = "https://api.openai.com/v1/chat/completions"
    
    # Prompt template
    prompt_template = """
    STRICTLY FOLLOW THESE RULES WHEN All Data are Extract All sub fields are include and 
    RESUME TEXT:
        {resume_text}
        Analyze the following resume text and extract structured information in EXACTLY this JSON format.
        Follow these rules STRICTLY:
        1. Return ONLY valid JSON
        2. Include ALL available information
        3. Use NULL for missing fields
        4. Maintain consistent field names
        5. Preserve the exact structure shown
        6. CAREER SUMMARY HANDLING:
        - Field should be named "summary" (always)
        - "summary": Combine content from:
            * "Career Objective"/"About Me"/"Professional Summary"/"Objectives"
            * Format: "Role with X years experience. [Skills]. Seeking [goal]."
            * Example: "Full-stack developer with 5+ years experience in React and Node.js. Seeking senior engineering role."
        - Content must be:
            * 2-3 sentences max
            * Begin with strong descriptor (e.g., "Results-driven...")
            * Include years of experience
            * End with career goals
        - Example: "Detail-oriented graphic designer with 5+ years experience creating marketing materials. Seeking senior designer role at innovative agency."
        
        7. EDUCATION EXTRACTION:
        - Extract details about each educational qualification. Include:
            * "degree": Degree obtained (e.g., "Bachelor's in Computer Science")
            * "institution": Name of institution
            * "major_field": Major subject (e.g., "Computer Science")
            * "education_level": Education level (e.g., "Undergraduate")
            * "start_date": Start date (e.g., "2018-09")
            * "completion_date": Completion date (e.g., "2022-06") or NULL
            * "gpa": GPA value (e.g., "3.8") or NULL
            * "gpa_scale": GPA scale (e.g., "4.0") or NULL
        
        8. PROJECT EXTRACTION:
        - Extract every project details . Include:
            * "Project name": Project title
            * "Project description": 1-2 sentence project description
            * "technologies": Technologies used in the project (e.g., ["React", "Node.js"])
        
        9. CERTIFICATION EXTRACTION:
        - Extract details each certification if available:
            * "Certification Name": Certification name
            * "Issuing Organization": Issuing organization (e.g., "Coursera")
            * "Date": Date obtained (e.g., "2021-12") or NULL
        
        10. TRAINING EXTRACTION:
        - Extract training details if available:
            * "Training Name": Training name
            * "Organization": Training organization
            * "Date": Date of completion (e.g., "2021-05")
        
        11. LANGUAGE EXTRACTION:
        - Extract languages spoken and proficiency level:
            * "Language": Language name (e.g., "English")
            * "Proficiency": Proficiency level (e.g., "Fluent", "Intermediate")
        
        REQUIRED OUTPUT JSON FORMAT:
        {{
            "summary": "Professional summary text here",
            "name": "Full legal name",
            "Date Of Birth": null,
            "email": "Primary email",
            "git-hub": "GitHub username",
            "phone": "Phone with country code",
            "address": {{
                "street": "Street address",
                "city": "City name",
                "state": "State/province code",
                "postal_code": "Postal code",
                "country": "Country code"
            }},
            "linkedIn": "Profile URL or null",
            "technical_skills": ["List", "Of", "Hard", "Skills"],
            "soft_skills": ["List", "Of", "Soft", "Skills"],
            "projects": [
                {{
                    "Project name": "Project name",
                    "Project description": "1-2 sentence description",
                    "technologies": ["List", "Of", "Tech", "Used"]
                }}
            ],
            "education": [
                {{
                    "degree": "Degree Name",
                    "institution": "Institution Name",
                    "major_field": "Major Subject",
                    "education_level": "Undergraduate",
                    "start_date": "YYYY-MM",
                    "completion_date": "YYYY-MM or null",
                    "gpa": "GPA value or null",
                    "gpa_scale": "Scale (4.0/5.0/etc) or null"
                }}
            ],
            "experience": [
                {{
                    "job_title": "Position title",
                    "company": "Employer name",
                    "duration": "YYYY-MM to YYYY-MM",
                    "responsibilities": ["Responsibility 1", "Responsibility 2"],
                    "skills": "Skills used",
                    "start_date": "YYYY-MM",
                    "end_date": "YYYY-MM or null"
                }}
            ],
            "languages": [
                {{
                    "name": "Language name",
                    "proficiency": "Native/Fluent/Intermediate/Basic"
                }}
            ],
            "certifications": [
                {{
                    "Certification Name": "Certification name",
                    "Issuing Organization": "Issuing organization",
                    "Date": "YYYY-MM or null"
                }}
            ],
            "training": [
                {{
                    "Training Name": "Training name",
                    "Organization": "Training organization",
                    "Date": "YYYY-MM"
                }}
            ]
        }}
    """

    payload = {
        "model": "gpt-4",  # Specify GPT-4 model
        "messages": [{"role": "user", "content": prompt_template.format(resume_text=text)}],
        "max_tokens": MAX_TOKENS  # Limit tokens to avoid exceeding the token budget
    }

     # Make the API request
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=50)
        response.raise_for_status()
        result = response.json()["choices"][0]["message"]["content"]
        if not result or not result.strip():
            print("OpenAI API returned empty content:", result)
            raise HTTPException(status_code=500, detail="OpenAI API returned empty content.")
        try:
            parsed_data = extract_json_from_response(result)
            normalized_data = normalize_resume_json(parsed_data)
            return normalized_data
        except Exception as e:
            print("OpenAI raw response:", result)  # For debugging
            raise HTTPException(status_code=500, detail=f"Error decoding JSON: {str(e)}")
    except requests.exceptions.RequestException as e:
        print(f"Error making request: {e}")
        raise HTTPException(status_code=500, detail=f"Error making request: {str(e)}")

def extract_json_from_response(response_text: str) -> dict:
    """
    Extract the first JSON object found in a string and parse it.
    """
    # Remove markdown code block markers if present
    response_text = response_text.strip()
    response_text = re.sub(r"^```(json)?", "", response_text, flags=re.IGNORECASE).strip()
    response_text = re.sub(r"```$", "", response_text).strip()
    # Find the first { and last }
    start = response_text.find("{")
    end = response_text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in response.")
    json_str = response_text[start:end+1]
    return json.loads(json_str)

def normalize_resume_json(data: dict) -> dict:
    """Ensure missing fields are null or empty list as appropriate."""
    # Define expected fields and their types
    expected = {
        "summary": None,
        "name": None,
        "Date Of Birth": None,
        "email": None,
        "git-hub": None,
        "phone": None,
        "address": {
            "street": None,
            "city": None,
            "state": None,
            "postal_code": None,
            "country": None
        },
        "linkedIn": None,
        "technical_skills": [],
        "soft_skills": [],
        "projects": [],
        "education": [],
        "experience": [],
        "languages": [],
        "certifications": [],
        "training": []
    }

    def fill_defaults(obj, template):
        for k, v in template.items():
            if k not in obj or obj[k] in ("N/A", "NA", "", None):
                obj[k] = [] if isinstance(v, list) else (None if v is None or isinstance(v, dict) else v)
            elif isinstance(v, dict):
                obj[k] = fill_defaults(obj.get(k, {}), v)
        return obj

    return fill_defaults(data, expected)