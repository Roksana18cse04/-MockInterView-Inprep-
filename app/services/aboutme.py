from fastapi import HTTPException
import pdfplumber
import httpx
import os
from io import BytesIO
from dotenv import load_dotenv
from typing import Any
from app.services.resumeExtract import extract_text_from_resume

# Load environment variables
load_dotenv(override=True)

# OpenAI API key from .env file
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
resume_text= extract_text_from_resume()
# Function to generate "About Me" text using OpenAI API

async def generate_about_me(resume_text: str) -> str:
    """Generate 'About Me' section using OpenAI's GPT model."""
    url = "https://api.openai.com/v1/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    prompt = f"Based on the following resume, write a professional 'About Me' section:\n\n{resume_text}"

    payload = {
        "model": "gpt-4.1", 
        "prompt": prompt,
        "max_tokens": 300,
        "temperature": 0.7,
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            about_me = result["choices"][0]["text"].strip()
            return about_me
        except httpx.HTTPStatusError as http_err:
            raise HTTPException(status_code=400, detail=f"HTTP error occurred: {str(http_err)}")
        except Exception as err:
            raise HTTPException(status_code=400, detail=f"Error generating 'About Me': {str(err)}")