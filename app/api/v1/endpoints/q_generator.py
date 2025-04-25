from fastapi import APIRouter
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

router = APIRouter()

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class InputData(BaseModel):
    topic: str

@router.post("/generate-questions")
def generate_questions(data: InputData):
    prompt = f"""
    Generate 5 interview questions based on the topic: "{data.topic}".
    Include a mix of technical, analytical, and situational questions.
    Just list the questions without any explanations or descriptions.
    Format:
    1. Question 1
    2. Question 2
    3. Question 3
    4. Question 4
    5. Question 5
    """

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    body = {
        "model": "mixtral-8x7b-32768",  # or "mixtral-8x7b-32768"
        "messages": [
            {"role": "system", "content": "You are an expert career assistant."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 300,
        "temperature": 0.7
    }

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers=headers,
        json=body
    )

    if response.status_code != 200:
        return {"error": response.json()}

    result = response.json()
    questions = result['choices'][0]['message']['content']
    print(questions)
    return {"questions": questions}

