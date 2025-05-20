from fastapi import HTTPException
import httpx
import os
import json
import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def generate_about_me(data):
  
    """
    Generate a professional 'About Me' section using OpenAI's GPT model and return as JSON.
    """
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    resume_str = json.dumps(data, indent=2, ensure_ascii=False)
    Prompt = f"""
        Please provide a 2.5 to 3-minute self-introduction for an interview based on the following resume data:
        {resume_str}

        Your response should briefly cover the following points:
        1. A summary of your professional background, including your name and current role.
        2. A quick overview of your professional background.
        3. Key skills, strengths, and expertise relevant to the role.
        4. Key accomplishments or achievements in your career.
        5. What motivates you and drives your success.
        6. How your previous experience has prepared you for this role.
        7. Why you are a good fit for this position and company.

        Please keep your response concise, engaging, and well-rounded to fit the 2.5 to 3-minute time frame.
    """



    payload = {
        "model": "gpt-4",
        "messages": [
            {"role": "user", "content": Prompt}
        ],
        "max_tokens": 500,
        "temperature": 0.7,
    }
    
    with httpx.Client(timeout=150) as client:
        try:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"].strip()
            
            # Extract JSON from the response (handles extra text/markdown)
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if match:
                result_json = json.loads(match.group())
                about_me = result_json.get("about_me", "").replace('\n\n', ' ').replace('\n', ' ')
                return {"about_me": about_me}
            else:
                # If not JSON, return as plain text in a JSON object
                about_me = content.replace('\n\n', ' ').replace('\n', ' ')
                return {"about_me": about_me}
        except httpx.HTTPStatusError as http_err:
            raise HTTPException(status_code=400, detail=f"HTTP error occurred: {str(http_err)}")
        except Exception as err:
            raise HTTPException(status_code=400, detail=f"Error generating 'About Me': {str(err)}")
