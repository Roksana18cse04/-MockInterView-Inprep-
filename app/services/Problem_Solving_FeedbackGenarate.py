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
    You are an AI interviewer providing feedback on provlem Solving Ability observed during the interview focusing on:
    Question: {data.question}
    Transcript: {data.transcript}
    Please write a short paragraph of feedback evaluating the user's problem solving. Focus on structure, logic, completeness, and clarity. 
    Do not mention any numeric score in the feedback.
    At the end, just internally set an overall accuracy score out of 100 in a variable called "score".
    The feedback should be short, unique, and beautifully representative with a motivational tone only 3 or 4 sentence only one paragraph.
    """
    
    # Step 2: OpenRouter API call
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "Referer": "https://your-domain.com"  # if you have a real domain, or just a placeholder
    }
    payload = {
        "model": "meta-llama/llama-3.1-8b-instruct",  # or "anthropic/claude-3-opus-20240229"
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    response = requests.post(url, headers=headers, json=payload, timeout=10)
    response.raise_for_status()
    result = response.json()["choices"][0]["message"]["content"]
    
    # Extract the score value
    score_value = None
    if "score =" in result:
        try:
            score_line = next(line for line in result.splitlines() if "score =" in line)
            score_value = int(score_line.split('=')[1].strip())
        except (StopIteration, ValueError, IndexError):
            score_value = None

    # Remove the 'score =' part from the feedback if it exists
    feedback = "\n".join(line for line in result.splitlines() if "score =" not in line).strip()

    return {
        "feedback": feedback,
        "score": score_value if score_value is not None else "Not available"
    }
