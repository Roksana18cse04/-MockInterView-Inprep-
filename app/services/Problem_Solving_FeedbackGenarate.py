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

def problem_solving_feedback(data: InputData):
    # Step 1: Build prompt
    prompt = f"""
    You are an AI interviewer. Your job is to evaluate the candidate's problem-solving ability.

    Question: {data.question}

    Transcript: {data.transcript}

    Please write a short paragraph of feedback evaluating the user's problem solving. Focus on structure, logic, completeness, and clarity. 
    Provide an overall accuracy score out of 100 based on these criteria, and return the percentage score as well. Be friendly and constructive.
    """

    # Step 2: OpenRouter API call
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "Referer": "https://your-domain.com"  # if you have a real domain, or just a placeholder
    }
    payload = {
        "model": "openai/gpt-3.5-turbo",  # or "anthropic/claude-3-opus-20240229"
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    response = requests.post(url, headers=headers, json=payload, timeout=10)
    response.raise_for_status()
    result = response.json()["choices"][0]["message"]["content"]
    accuracy_score = None
    if "Score" in result:
        # Search for percentage within the response text
        words = result.split()
        for word in words:
            if word.endswith("%"):
                try:
                    accuracy_score = float(word.strip('%'))
                    break
                except ValueError:
                    accuracy_score = None
    return {
        "feedback": result,
        "score": accuracy_score if accuracy_score else "Not available"
    }