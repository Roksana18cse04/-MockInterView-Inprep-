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
    num: int

@router.post("/generate-questions")
def generate_questions(data: InputData):
    prompt = f"""
        Generate {data.num} interview questions based on the topic: "{data.topic}".
        Include a mix of technical, analytical, and situational questions.
        Return the questions as a valid Python list of strings, like this:
        [
            "Question 1?",
            "Question 2?",
            ...
        ]
        Do not include any extra explanation or text.
        """


    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    body = {
        "model":"llama3-70b-8192",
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

