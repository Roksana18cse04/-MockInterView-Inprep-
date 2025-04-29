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
        Analyze this response strictly for relevance to the question. Follow these steps:

        1. Relevance Check (MANDATORY FIRST STEP):
        - Question: "{data.question}"
        - Response: "{data.transcript}"
        - If the response doesn't directly address the question, say: 
        "You focused on [X] when the question asked about [Y]. For better answers, [specific corrective action]."

        2. Only if relevant:
        - Highlight 1 specific strength ("Your approach to [specific aspect] worked well because...")
        - Suggest 1 concrete improvement ("Next time, consider adding [missing element] like '[example]'")
        - Encourage ("This shows good progress in [skill area]!")

        3. Rules:
        - ALWAYS start with relevance judgment
        - Keep to 3 sentences MAX
        - Never use "feedback" or "score"
        - Internally set score: relevance(50%), logic(25%), clarity(15%), completeness(10%).
        - For irrelevant answers, score caps at 40 
        - Never show scoring logic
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
