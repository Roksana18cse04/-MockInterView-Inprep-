from fastapi import HTTPException
import httpx
import os
import json
import re
from dotenv import load_dotenv
from rapidfuzz import process

# Load environment variables
load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
POSITIONS_URL = "https://ai-interview-server-s2a5.onrender.com/api/v1/positions/getAllPositions"


def fetch_positions() -> list[dict]:
    """Fetch all existing positions from the positions API."""
    resp = httpx.get(POSITIONS_URL, timeout=30)
    resp.raise_for_status()
    return resp.json().get("data", [])


def match_position_name(
    role_name: str, positions: list[dict]
) -> tuple[bool, str | None, str]:
    """Match role_name against existing positions using fuzzy matching."""
    pos_names = [pos['questionBank_name'] for pos in positions]
    match_name, score, index = process.extractOne(role_name, pos_names)

    if score >= 80:
        matched_position = positions[index]
        return True, matched_position["_id"], matched_position["questionBank_name"]

    return False, None, role_name


def generate_about_me(data: dict) -> dict:
    """Generate the 'About Me' summary and match the position against the existing list."""
    positions = fetch_positions()
    resume_str = json.dumps(data, indent=2, ensure_ascii=False)

    prompt = f"""
        Please carefully analyze the following resume data, focusing on key skills, projects, and achievements relevant to the job market:

        {resume_str}

        Based on this analysis, do the following:

        1. Write a polished, professional 2.5 to 3-minute self-introduction for an interview, in the first person (using "I" and "me"), that covers:
        - My name and current role
        - Key skills, strengths, and expertise
        - Major projects and career achievements
        - What motivates me professionally
        - Why I’m a strong fit for this role and company

        2. Identify the most relevant job role or position that matches my background and skills.

        3. Compare the inferred role against this list of existing positions:
        {[pos['questionBank_name'] for pos in positions]}

        4. End your response with ONLY a single valid JSON object containing:
        {{
            "about_me": "<the self-introduction text>",
            "role_name": "<the inferred role>",
            "is_position": true or false,
            "position_id": "<the id if a match is found, otherwise null>",
            "position_name": "<the matched position name if found, otherwise role_name>"
        }}
        example:
        {{
            "about_me": "I am a software engineer with a passion for developing innovative solutions...",
            "role_name": "Software Engineer",
            "is_position": true,
            "position_id": "1234567890abcdef",
            "position_name": "Software Engineer"
        }} 
        or
        {{
            "about_me": "I am a data scientist with expertise in machine learning and data analysis...",
            "role_name": "Data Scientist",      
            "is_position": false,
            "position_id": null,
            "position_name": "Data Scientist"
        }}
        **Do not include any extra text outside the JSON.** The output must end with this JSON object and nothing else.
       
        Make sure the JSON is output **exactly at the end** with no extra commentary.
        """


    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": "gpt-4",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
        "temperature": 0.7,
    }

    try:
        with httpx.Client(timeout=150) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()

        result = response.json()
        content = result["choices"][0]["message"]["content"].strip()

        # Extract JSON from the response
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            # Fallback if JSON not found
            return {
                "about_me": content.replace('\n\n', ' ').replace('\n', ' '),
                "is_position": False,
                "position_id": None,
                "position_name": "",
                "role_name": "",
            }

        # Parse the JSON response
        result_json = json.loads(match.group())
        about_me = result_json.get("about_me", "").replace('\n\n', ' ').replace('\n', ' ')
        role_name = result_json.get("role_name", "")

        # Fetch positions & do final match to get accurate position id & name
        positions = fetch_positions()
        is_position, position_id, position_name = match_position_name(role_name, positions)

        return {
            "about_me": about_me,
            "role_name": role_name,
            "is_position": is_position,
            "position_id": position_id,
            "position_name": position_name,
        }

    except httpx.HTTPStatusError as http_err:
        raise HTTPException(status_code=400, detail=f"HTTP error occurred: {str(http_err)}")
    except Exception as err:
        raise HTTPException(status_code=400, detail=f"Error generating 'About Me': {str(err)}")
