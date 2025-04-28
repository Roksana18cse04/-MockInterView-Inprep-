from fastapi import APIRouter
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

router = APIRouter()
load_dotenv(override=True)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

class InputData(BaseModel):
    question: str
    transcript: str

@router.post("/overall-generator")
def overall_generator(data: InputData):
    # Step 1: Build prompt
    prompt = f"""
    You are an AI interviewer. Your job is to evaluate the candidate's problem-solving ability.

    Question: {data.question}

    Transcript: {data.transcript}

    Please write a short paragraph of feedback evaluating the user's problem solving. Focus on structure, logic, completeness, and clarity. Be friendly and constructive.
    """
    # Step 2: OpenRouter API call
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "ai-mock-interview",  # Optional but recommended for OpenRouter analytics
    }
    payload = {
        "model": 'openai/gpt-3.5-turbo', 
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    result = response.json()["choices"][0]["message"]["content"]

    print(result)
    return {"feedback": result}
