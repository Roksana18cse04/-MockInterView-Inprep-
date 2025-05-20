from fastapi import APIRouter
from pydantic import BaseModel
import requests
import os
import json
from dotenv import load_dotenv

router = APIRouter()

load_dotenv()
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # Your OpenAI API key

@router.post("/generate-questions")
def generate_questions(topic: str):
    prompt = f"""
        Generate interview questions based on the topic: "{topic}".
        The topic also includes a number indicating how many questions to generate (e.g., "3" in "python developer, 3 analytical").
        For each question, estimate an appropriate time limit in seconds based on complexity.
        Return the result as a valid Python list of dictionaries like:
        [
            {{"question": "Question 1?", "time_limit": 90}},
            {{"question": "Question 2?", "time_limit": 180}},
            ...
        ]
        The number of questions should match the number provided in the topic description (e.g., if the topic is "python developer, 3", generate 3 questions).
        No extra explanation or formatting.
        """


    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }

    body = {
        "model":"gpt-4",
        "temperature": 0.7,
        "messages": [
            {"role": "system", "content": "You are an expert career assistant."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 300,
        "temperature": 0.7
    }

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers=headers,
        json=body
    )

    if response.status_code != 200:
        return {"error": response.json()}

    result = response.json()
    questions = result['choices'][0]['message']['content']
    # questions_cleaned = json.loads( questions.encode().decode('unicode_escape').replace('\n', ' ').replace('\\','').strip() )
    questions_cleaned = json.loads(questions.replace('\n', ' ').replace('\\', ''))
    
    print(questions_cleaned)
    return {"questions": questions_cleaned}
