from fastapi import APIRouter
from pydantic import BaseModel
from app.services.extract_json_from_response import extract_json_from_llm
import requests
import os
import json
from dotenv import load_dotenv
import httpx

router = APIRouter()

load_dotenv()
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # Your OpenAI API key


@router.post("/generate-questions")
async def generate_questions(topic: str):
    prompt = f"""
        Generate speaking (verbal) interview questions based on the topic: "{topic}".
        The topic also includes a number indicating how many questions to generate (e.g., "3" in "python developer, 3 analytical").
        Each question should:
        - Be either open-ended or MCQ.
        - Have a "question" string.
        - If it's an MCQ, include options inline like: options:[a. ..., b. ..., c. ..., d. ...]
        - Have a "time_limit" appropriate to the complexity.

        Return only a Python list of dictionaries like:
        [
        {{"question": "Explain abstraction in OOP.", "time_limit": 90}},
        {{"question": "Which of these is not a keyword in Python? options:[a. def, b. class, c. return, d. function]", "time_limit": 60}}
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
        "max_tokens": 500,
        "temperature": 0.7
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=body
        )
    # if response.status_code != 200:
    #     return {"error": response.json()}
    # # result = response.json()
    # print("llm_response-------------", response)
    # result = response['choices'][0]['message']['content']
    # questions = extract_json_from_llm(result)
    # # questions_cleaned = json.loads( questions.encode().decode('unicode_escape').replace('\n', ' ').replace('\\','').strip() )
    # questions_cleaned = questions.replace('\n', ' ').replace('\\', '')
    
    # print(questions_cleaned)
    # return {"questions": questions_cleaned}
    if response.status_code != 200:
        return {"error": response.json()}

    
    result = response.json()['choices'][0]['message']['content']
    print("llm_response-------------", result)
    # questions = extract_json_from_llm(result)
    questions_cleaned = result.replace('\n', ' ').replace('\\', '')
    
    print(questions_cleaned)
    return {"questions": questions_cleaned}

    # print("llm_response-------------", result)

    # # If it's a JSON string inside a JSON string:
    # try:
    #     # First, parse the outer string
    #     parsed = json.loads(result)

    #     # Then, parse the `questions` field
    #     questions_cleaned = json.loads(parsed["questions"])
    # except Exception as e:
    #     print("Parsing error:", e)
    #     questions_cleaned = []

    # # Now questions_cleaned is a real list of dicts
    # return {"questions": questions_cleaned}
