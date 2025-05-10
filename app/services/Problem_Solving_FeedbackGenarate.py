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

        3. Content Accuracy Check:
        - Verify factual claims in the response (if any)
        - Provide a content accuracy score (0-100) based on factual correctness
        - Note: "Content Accuracy Score: [score]" on a separate line

        4. Rules:

        - ALWAYS start with relevance judgment
        - Keep to 3 sentences MAX for feedback
        - Never use "feedback" or "score" in the main feedback text
        - Internally set score: relevance(50%), logic(25%), clarity(15%), completeness(10%)
        - For irrelevant answers, score caps at 40 
        - Include both scores in this format:
        score: [score]
        Content Accuracy Score: [score]
        - Never show scoring logic in the feedback text
        """
    
    # Step 2: OpenRouter API call
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "Referer": "https://your-domain.com"
    }
    payload = {
        "model": "meta-llama/llama-3.1-8b-instruct",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    response = requests.post(url, headers=headers, json=payload, timeout=10)
    response.raise_for_status()
    result = response.json()["choices"][0]["message"]["content"]
    
    # Extract scores from the response
    overall_score = None
    content_accuracy_score = None
    
    # Parse the response to find scores
    for line in result.splitlines():
        if "score:" in line:
            try:
                overall_score = int(line.split(':')[1].strip())
            except (ValueError, IndexError):
                overall_score = None
        elif "Content Accuracy Score:" in line:
            try:
                content_accuracy_score = int(line.split(':')[1].strip())
            except (ValueError, IndexError):
                content_accuracy_score = None

    # Remove score lines from the feedback
    feedback_lines = [
        line for line in result.splitlines() 
        if "score:" not in line 
        and "Content Accuracy Score:" not in line
    ]
    feedback = "\n".join(feedback_lines).strip()

    return {
        "feedback": feedback,
        "score": overall_score if overall_score is not None else "Not available",
        "content_accuracy_score": content_accuracy_score if content_accuracy_score is not None else "Not available"
    }