from fastapi import HTTPException
import pdfplumber
import httpx
import os
from io import BytesIO
from typing import Optional, Dict, Any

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
    
    prompt = f"""
        Analyze the following resume text and extract structured information in EXACTLY this JSON format.
        Follow these rules STRICTLY:
        1. CAREER SUMMARY HANDLING:
        - Field should be named "summary" (always)
        - Capture content from these sections if present:
            * "Career Objective"
            * "About Me" 
            * "Professional Summary"
            * "Objectives"
        - Content must be:
            * 2-3 sentences max
            * Begin with strong descriptor (e.g., "Results-driven...")
            * Include years of experience
            * End with career goals
        - Example: "Detail-oriented graphic designer with 5+ years experience creating marketing materials. Seeking senior designer role at innovative agency."
        2. Return ONLY valid JSON
        3. Include ALL available information
        4. Use NULL for missing fields
        5. Maintain consistent field names
        6. Preserve the exact structure shown

        RESUME TEXT:
        {text}

        REQUIRED OUTPUT JSON FORMAT:
        {{
            
        "summary": "Professional summary text here",
        "name": "Full legal name",
        "Date Of Birth : "user Birth Date if Available ",
        "email": "Primary email",
        "git-hub":"GitHub User name",
        "phone": "Phone with country code",
        "address": "Full mailing address",
        "linkedIn": "Profile URL or NULL",
        "Objectives" :"profile Careire objectives, about me, "
        "technical_skills": ["List", "Of", "Hard", "Skills"],
        "soft_skills": ["List", "Of", "Soft", "Skills"],
        "projects": [
            {{
            "name": "Project name",
            "description": "1-2 sentence description",
            "technologies": ["List", "Of", "Tech", "Used"]
            }}
        ],
        "education": [
            {{
            "degree": "Degree name",
            "institution": "School name",
            "year": "Graduation year",
            "gpa": "GPA if available"
            }}
        ],
        "experience": [
            {{
            "job_title": "Position title",
            "company": "Employer name",
            "duration": "MM/YYYY-MM/YYYY",
            "responsibilities": [
                "Bullet point 1",
                "Bullet point 2"
            ]
            }}
        ],
        "achievements": ["List", "Of", "Awards"],
        "references": [
            {{
            "name": "Reference name",
            "relationship": "Professional relationship",
            "contact": "Email/phone"
            }}
        ],
        "languages": [
            {{
            "name": "Language name",
            "proficiency": "Native/Fluent/Intermediate/Basic"
            }}
        ],
        "certifications": ["List", "Of", "Certifications"]
        }}

        SPECIAL INSTRUCTIONS:
        1. For dates: Always use "MM/YYYY" format
        2. For skills: Remove duplicates and group similar terms
        3. For education: Include most recent degree first
        4. For experience: Include current/most recent job first
        5. Clean all text (remove special characters except ,.-)
        6. If field not found, use NULL (never empty array/object)

        EXAMPLE OUTPUT:
        {{
        "name": "John David Smith",
        "email": "john.smith@example.com",
        "phone": "+1 (555) 123-4567",
        "address": "123 Main Street, New York, NY 10001",
        "linkedIn": "linkedin.com/in/john-smith",
        "technical_skills": ["Python", "TensorFlow", "AWS"],
        "soft_skills": ["Team Leadership", "Problem Solving"],
        "projects": [
            {{
            "name": "AI Resume Parser",
            "description": "Built NLP pipeline for resume extraction",
            "technologies": ["Python", "spaCy"]
            }}
        ],
        "education": [
            {{
            "degree": "MS Computer Science",
            "institution": "Stanford University",
            "year": "2020",
            "gpa": "3.8"
            }}
        ],
        "experience": [
            {{
            "job_title": "Senior AI Engineer",
            "company": "Google",
            "duration": "01/2021-Present",
            "responsibilities": [
                "Lead ML model development",
                "Optimized inference pipelines"
            ]
            }}
        ],
        "achievements": ["Google Excellence Award 2022"],
        "references": [
            {{
            "name": "Dr. Sarah Johnson",
            "relationship": "Thesis Advisor",
            "contact": "s.johnson@stanford.edu"
            }}
        ],
        "languages": [
            {{
            "name": "English",
            "proficiency": "Native"
            }}
        ],
        "certifications": ["AWS Certified ML Specialist"]
        }}
        """
    
    payload = {
        "model": "mistralai/mistral-7b-instruct",
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"}
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(OPENROUTER_API_URL, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"OpenRouter API error: {e.response.text}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"API connection failed: {str(e)}")