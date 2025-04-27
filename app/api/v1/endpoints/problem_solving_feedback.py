from fastapi import APIRouter
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

router = APIRouter()
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

class InputData(BaseModel):
    question: str
    transcript: str

@router.post("/problem-solving-feedback")
def problem_solving_endpoint(data: InputData):
    # Step 1: Build prompt
    prompt = f"""
    You are an AI interviewer. Your job is to evaluate the candidate's problem-solving ability.

    Question: {data.question}

    Transcript: {data.transcript}

    Please write a short paragraph of feedback evaluating the user's problem solving. Focus on structure, logic, completeness, and clarity. Be friendly and constructive.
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

    print(result)
    return {"feedback": result}

# from fastapi import APIRouter
# from pydantic import BaseModel
# import os

# # 🔥 Patch for Clarifai on Windows
# if "HOME" not in os.environ:
#     os.environ["HOME"] = os.environ.get("USERPROFILE", "")

# from clarifai.client.model import Model
# from dotenv import load_dotenv

# router = APIRouter()
# load_dotenv()

# CLARIFAI_PAT = os.getenv("CLARIFAI_PAT")  # Your Clarifai Personal Access Token
# MODEL_URL= "https://clarifai.com/meta/Llama-3/models/Llama-3_2-3B-Instruct"  # Adjust depending on what model you use

# class InputData(BaseModel):
#     question: str
#     transcript: str

# @router.post("/problem-solving-feedback")
# def problem_solving_endpoint(data: InputData):
#     # Step 1: Build prompt
#     prompt = f"""
#     You are an AI interviewer. Your job is to evaluate the candidate's problem-solving ability.

#     Question: {data.question}

#     Transcript: {data.transcript}

#     Please write a short paragraph of feedback evaluating the user's problem solving. Focus on structure, logic, completeness, and clarity. Be friendly and constructive.
#     """

#     # Step 2: Clarifai model inference
#     model = Model(url=MODEL_URL, pat=CLARIFAI_PAT)

#     response = model.predict_by_bytes(prompt.encode(), input_type="text")
#     feedback = response.outputs[0].data.text.raw

#     print(feedback)
#     return {"feedback": feedback}
