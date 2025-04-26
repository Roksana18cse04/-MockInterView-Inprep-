from fastapi import APIRouter
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv
from app.models.request import InputData 

router = APIRouter()
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def problem_solving_Feedback(data: InputData):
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
        "HTTP-Referer": "your-app-name-or-domain",  # Optional but recommended for OpenRouter analytics
    }
    payload = {
        "model": "meta-llama/llama-3.3-70b-instruct",  # or "anthropic/claude-3-opus-20240229"
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    result = response.json()["choices"][0]["message"]["content"]
    accuracy_score = None
    if "score" in result:
        # Search for percentage within the response text
        print(".....................score")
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
        "accuracy_percentage": accuracy_score if accuracy_score else "Not available"
    }