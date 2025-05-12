from fastapi import HTTPException
import pdfplumber
import httpx
import os
import json
from io import BytesIO
from typing import Optional, Dict, Any
from dotenv import load_dotenv


load_dotenv(override=True) 
# Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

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

async def parse_resume_with_openrouter(text: str) -> Dict[str, Any]:
    """Send resume text to OpenRouter API for structured extraction"""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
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
        
        12. EXPERIENCE EXTRACTION:
        - Extract details about each work experience. Include:
        * "Company": Company name
        * "Job title": Position title
        * "Duration": Employment duration (e.g., "2020-01 to 2022-12")
        * "Responsibilities": List of responsibilities (e.g., ["Developed software", "Led team"])
        * "Skills": Skills used (e.g., "Python, Java")
        * "Achievements": Achievements (e.g., "Improved efficiency by 30%")
        * "Start date": Start date (e.g., "2020-01")
        * "End date": End date (e.g., "2022-12") or NULL
        * "Location": Location (e.g., "New York, USA")
        * "
        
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
        "model": "openai/gpt-3.5-turbo",
        "messages": [{"role": "user", "content": prompt_template.format(resume_text=text)}],
        "response_format": {"type": "json_object"}
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(OPENROUTER_API_URL, json=payload, headers=headers)
            response.raise_for_status()

            # Get the response JSON
            response_data = response.json()
            
            # Extract the content which should be a JSON string
            content = response_data["choices"][0]["message"]["content"]
            
            try:
                # Parse the JSON content directly
                parsed_data = json.loads(content)
                return parsed_data
            except json.JSONDecodeError as e:
                # If parsing fails, try to clean the content
                try:
                    # Remove extra backslashes and newlines
                    cleaned_content = content.replace('\\"', '"').replace('\\n', '')
                    parsed_data = json.loads(cleaned_content)
                    return parsed_data
                except json.JSONDecodeError:
                    raise HTTPException(
                        status_code=500,
                        detail=f"Failed to parse JSON response from OpenRouter: {str(e)}. Content: {content}"
                    )

    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"OpenRouter API error: {e.response.text}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"API connection failed: {str(e)}")