from fastapi import APIRouter
from pydantic import BaseModel
import requests
import json
import os
from dotenv import load_dotenv

router = APIRouter()
load_dotenv(override=True)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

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
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    # Set the headers with Authorization
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "Referer": "https://your-domain.com"  # Add your actual domain if necessary
    }
    
    # Prepare the payload for the request
    payload = {
        "model": "meta-llama/llama-3.1-8b-instruct",  # Or use "anthropic/claude-3-opus-20240229" if desired
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7  # Adjust temperature for creativity/accuracy balance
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
    # Step 1: Build prompt
    # prompt = f"""
    #     Analyze this response strictly for relevance to the question. Follow these steps:

    #     1. Relevance Check (MANDATORY FIRST STEP):
    #     - Question: "{data.question}"
    #     - Response: "{data.transcript}"
    #     - If the response doesn't directly address the question, say: 
    #     "You focused on [X] when the question asked about [Y]. For better answers, [specific corrective action]."

    #     2. Only if relevant:
    #     - Highlight 1 specific strength ("Your approach to [specific aspect] worked well because...")
    #     - Suggest 1 concrete improvement ("Next time, consider adding [missing element] like '[example]'")
    #     - Encourage ("This shows good progress in [skill area]!")

    #     3. Rules:
    #     - ALWAYS start with relevance judgment
    #     - Keep to 3 sentences MAX
    #     - Never use "feedback" or "score"
    #     - Internally set score: relevance(50%), logic(25%), clarity(15%), completeness(10%).
    #     - For irrelevant answers, score caps at 40 
    #     - Never show scoring logic
    #     """

    expected_answer = generate_answer(data.question)
    print(f"Expected Answer--------------: {expected_answer}")
    if expected_answer is None:
        return {
            "feedback": "Error generating expected answer.",
            "score": "Not available"
        }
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
            - Do not include any other text or explanations.
            """

        
        # Step 2: OpenRouter API call
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "Referer": "https://your-domain.com"  # if you have a real domain, or just a placeholder
        }
        payload = {
            "model": "openai/gpt-3.5-turbo",  # or "anthropic/claude-3-opus-20240229"
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=15)
            response.raise_for_status()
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
        
        
