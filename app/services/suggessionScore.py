
import requests
from fastapi import APIRouter
import requests
import os
from dotenv import load_dotenv
from app.models.request import FeedbackData,FeedbackScore

router = APIRouter()
load_dotenv(override=True)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"  # Adjust the URL based on OpenRouter API docs

# Define OpenRouter API endpoint and your API key


def calculate_mock_interview_score(data: FeedbackScore):
    # Calculate total score based on weighted average
    total_score = (data.articulation_score * 0.3) + (data.behavioral_score * 0.2) + (data.problem_solving_score *0.5)
    # Return total score
    return {"total_score":total_score}

def generate_overall_feedback(data: FeedbackData):
    # Construct the prompt to send to OpenRouter
    # prompt = f"""
    # The following are individual feedbacks for a candidate in a mock interview:

    # Articulation Feedback: {data.articulation_feedback}
    # Behavioral Feedback: {data.behavioral_feedback}
    # Problem-Solving Feedback: {data.problem_solving_feedback}

    # Please provide an overall summary of the candidate's performance, highlighting areas for improvement and offering specific suggestions on how the candidate can improve in articulation, behavior, and problem-solving.
    # """
    
    prompt = """
    you are an Intelligent Interviewer. Generate concise, friendly, and constructive feedback for a mock interview candidate based on their performance in three areas: 
    articulation, behavioral skills, and problem-solving.
        Articulation Feedback: {data.articulation_feedback}
        Behavioral Feedback: {data.behavioral_feedback}
        Problem-Solving Feedback: {data.problem_solving_feedback}
    Start with encouragement (acknowledge a strength or effort).
    Highlight 1-2 key areas for improvement (specific and actionable).
    Offer a practical suggestion for each area.
    End on a motivating note .
    Only Focus on What can he/she do better .
    The feedback should be short, unique, and beautifully representative with a motivational tone only 3 or 4 sentence only one paragraph.
    """

    # Send request to OpenRouter API
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "openai/gpt-3.5-turbo",  # Adjust the model name if necessary
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 300,
        "temperature": 0.7
    }

    response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=10)

    # Parse the response and return the overall feedback
    if response.status_code == 200:
        result = response.json()
        overall_feedback = result['choices'][0]['message']['content'].strip()
        return {"overall_feedback":overall_feedback}
    else:
        return {"error": "Error generating feedback", "details": response.text}
