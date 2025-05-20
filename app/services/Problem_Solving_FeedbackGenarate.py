from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests
import json
import os
from dotenv import load_dotenv

router = APIRouter()
load_dotenv(override=True)

# OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  

class InputData(BaseModel):
    question: str
    transcript: str
def generate_answer(question):
    prompt = f"""
        You are an AI tutor helping beginners understand technical interview questions.

        Question: "{question}"

        Give a clear, correct, and simple answer. Use plain language that a beginner can understand.
        Avoid jargon unless necessary, and give short explanations where helpful.

        Just give the ideal answer—no extra text or explanations before or after.
        """

    # Define the OpenRouter API URL
    url = "https://api.openai.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",  # Your OpenAI API key, e.g. sk-xxx
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gpt-4",  # Or "gpt-4-turbo", "gpt-3.5-turbo", depending on your access
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 500  # Optional: define to limit response length
    }

    # Make the API request
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        response.raise_for_status()  # Check for HTTP errors
        result = response.json()["choices"][0]["message"]["content"]
        return result.strip()  # Return the generated answer
    except requests.exceptions.RequestException as e:
        print(f"Error making request: {e}")
        return None

def problem_solving_feedback(data: InputData):

    if data.expected_answer is not None:
        # If expected_answer is provided, use it directly
        expected_answer = data.expected_answer
    else:
        expected_answer = generate_answer(data.question)

    print(f"Expected Answer--------------: {expected_answer}")
    if expected_answer is None:
        raise HTTPException(
            status_code=422,
            detail={
                "feedback": "Error generating expected answer.",
                "score": "Not available"
            }
        )
    else:
        prompt = f"""
            You are an expert interviewer evaluating a candidate's answer in a mock technical interview.

            Step 1: Relevance Check (MANDATORY FIRST STEP)
            - Question: "{data.question}"
            - Response: "{data.transcript}"

            If the response does not directly answer the question:
            - Say: "You focused on [X] when the question asked about [Y]. For better answers, [suggest correction]."
            - Set:
            {{
                "feedback": ""The answer was not relevant enough to evaluate problem solving."",
                "score": {{
                    "content_accuracy": 0,
                    "problem_solving_accuracy": 0
                }}
            }}
            - Output only the JSON result in the format described below.

            Otherwise, if the response is relevant, continue:

            Step 2: Evaluate Against Expected Answer
            - Expected Answer: "{expected_answer}"

            1. "content_accuracy" (0–100):
            - How factually correct and complete is the answer?
            - Does it include the key concepts from the expected answer without major errors or omissions?

            2. "problem_solving_accuracy" (0–100):
            - How well does the answer demonstrate structured, logical reasoning?
            - Is the candidate thinking clearly and solving the problem step by step?

            3. "problem_solving_feedback" (3–4 sentences max):
            - Explain what the candidate did well and where they can improve.
            - Focus only on their problem-solving skill — do not mention grammar or style.

            Output your evaluation strictly follow in this **JSON format only** :

            {{
                "feedback": "<short paragraph>",
                "score": {{
                    "content_accuracy": <0–100>,
                    "problem_solving_accuracy": <0–100>
                }}
            }}
            "problem_solving_feedback": (3–4 sentences max):
            - Speak **directly** to the candidate using “you” (e.g., “You explained...”, “You could improve by...”)
            - Focus on logical reasoning and structure.
            - Do not mention background, experience, grammar, or personal style.

            - Do not include any other text or explanations.
            """

        
        # Step 2: OpenRouter API call
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json",
            "Referer": "https://your-domain.com"  # if you have a real domain, or just a placeholder
        }
        payload = {
            "model": "gpt-4",  # or "anthropic/claude-3-opus-20240229"
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 300,
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=15)
            response_data = response.json()
            response.raise_for_status()
            if "error" in response_data:
                raise ValueError(f"API error: {response_data['error']['message']}")

            try:
                result = response_data["choices"][0]["message"]["content"]
            except KeyError:
                raise ValueError(f"Unexpected response format: {response_data}")
            result = response.json()["choices"][0]["message"]["content"]
            print(f"Raw response problem solving feedback-----------: {result}")
            feedback_json = json.loads(result.encode().decode('unicode_escape').replace('\n', ' ').replace('\\','').strip())
            return feedback_json

        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            return {"feedback": "LLM request failed.", "score": "Not available"}
        except json.JSONDecodeError:
            print(f"JSON decode error. Raw response: {result}")
            return {"feedback": result, "score": "Unstructured response"}
        
        
