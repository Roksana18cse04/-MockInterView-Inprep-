import os
import json
import requests
import httpx
import re 
from typing import List, Tuple
from rapidfuzz import process
from app.services.matcher import find_new_skills, match_interview_name, match_position_name
from app.services.extract_json_from_response import extract_json_from_llm
from dotenv import load_dotenv
# Load environment variables from .env file
load_dotenv(override=True)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ALL_INTERVIEW_URL = "https://api.inprep.ai/api/v1/positions/getAllInterviews"
ALL_POSITIONS_URL = "https://api.inprep.ai/api/v1/positions/getAllPositions"

print(OPENAI_API_KEY)


def fetch_interviews() -> List[dict]:
    resp = requests.get(ALL_INTERVIEW_URL)
    resp.raise_for_status()
    return resp.json().get("data", [])

def fetch_positions(interview_id: str) -> List[dict]:
    url = f"https://api.inprep.ai/api/v1/positions/getAllPositions?interviewId={interview_id}"
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.json().get("data", [])

def fix_stringified_list(input_list: List) -> List[str]:
    # Handles: ['["item1", "item2"]'] → ["item1", "item2"]
    print("input list------------", input_list)
    if len(input_list) == 1 and isinstance(input_list[0], str) and input_list[0].startswith("["):
        try:
            print("skills=======================", input_list)
            return json.loads(input_list[0])
        except json.JSONDecodeError:
            pass
    return input_list

def update_position_skills(position_id: str, new_skills: List[str]) -> bool:
    try:
        # Step 1: Fetch current position data
        position_info = requests.get(
            f"https://api.inprep.ai/api/v1/interview/get_question_bank?questionBank_id={position_id}",
            # timeout=10
        )
        position_info.raise_for_status()
        position_info = position_info.json()
        print("position info............................", position_info)
        current_skills = position_info['body'][0].get("what_to_expect", [])
        print("old_skills--------------", current_skills)
        print("new skills-------------", new_skills)

        truly_new = find_new_skills(current_skills, new_skills)
        print("truly new skills---------", truly_new)
        if not truly_new:
            print("No new skills to add.")
            return True  # Nothing to update
        
        merged_skills = current_skills + truly_new
        print("merged_skills-----------", merged_skills)
        # Step 4: Push update
        payload = {"what_to_expect": merged_skills}
        files = {
            'data': (None, json.dumps(payload), 'application/json'),
        }
        post_resp = requests.post(
            f"https://api.inprep.ai/api/v1/positions/update_question_bank_by_ai?question_bank_id={position_id}",
            files=files
            # timeout=10
        )
        post_resp.raise_for_status()
        print("update skills based on position------------", post_resp.json())
        if post_resp.status_code == 200:
            return "successfully updated new skills"

    except requests.RequestException as e:
        print(f"Error updating skills: {e}")
        return False



def create_interview(role_name: str, interview_detail: str) -> Tuple[str, str]:
    interview_name = role_name.strip()
    payload = {
        "interview_name": interview_name,
        "description": interview_detail
    }
    files = {
        'data': (None, json.dumps(payload), 'application/json'),
    }
    resp = requests.post(
        "https://api.inprep.ai/api/v1/positions/create_mock_interview_by_Ai",
        files=files
    )
    resp.raise_for_status()
    result = resp.json()
    created_interview = result["body"]
    return created_interview["_id"], created_interview["interview_name"]

def create_position(position_name: str, interview_id: str, position_detail: str, skills: List[str], question_type: str = "Multiple Choice") -> Tuple[str, str]:

    payload = {
        "interview_id": interview_id,
        "questionBank_name": position_name.strip(),
        "duration": "45",
        "difficulty_level": "Beginner",
        "question_Type": question_type,
        "description": position_detail.strip(),
        "what_to_expect": skills
    }
    files = {
        'data': (None, json.dumps(payload), 'application/json')
    }
    resp = requests.post(
        "https://api.inprep.ai/api/v1/positions/create_question_bank_by_Ai",
        files=files
    )
    resp.raise_for_status()
    result = resp.json()
    created_position = result["body"]
    print("created position----------------", create_position)
    return created_position["_id"], created_position["questionBank_name"]

# ------------------ MAIN PIPELINE PROCESS ------------------
def process_interview(
    role_name: str,
    interview_detail: str,
    position_name: str,
    position_detail: str,
    skills: List[str]
) -> dict:
    
    # Fix stringified skills lists
    if not isinstance(skills, list):
        skills = fix_stringified_list(skills)
        print("cleaned skills===============", skills)

    # Step 1: Try to match interview
    interviews = fetch_interviews()
    interview_matched, interview_id, interview_name = match_interview_name(role_name, interviews)

    if interview_matched:
        # Step 2: Try to match position inside matched interview
        positions = fetch_positions(interview_id)
        print("successfully fetched position-------", positions)
        position_matched, position_id, position_name = match_position_name(position_name, positions)

        if position_matched:
            print("matched single position id--------------", position_id)
            updated = update_position_skills(position_id, skills)
            position_status = "matched_and_updated" if updated else "matched"
        else:
            position_id, position_name = create_position(position_name, interview_id, position_detail, skills)
            position_status = "created"

        interview_status = "matched"

    else:
        # Interview not matched → create new interview then create position
        interview_id, interview_name = create_interview(role_name, interview_detail)
        position_id, position_name = create_position(position_name, interview_id, position_detail, skills)
        interview_status = "created"
        position_status = "created"

    print(f"\nFinal Result:")
    print(f"Interview: {interview_status} | ID: {interview_id}, Name: {interview_name}")
    print(f"Position: {position_status} | ID: {position_id}, Name: {position_name}")

    return {
        "interview": {
            "matched": interview_matched,
            "id": interview_id,
            "name": interview_name,
            "status": interview_status
        },
        "position": {
            "matched": position_status in ["matched", "matched_and_updated"],
            "id": position_id,
            "name": position_name,
            "status": position_status
        }
    }

# Step 3: Update Position Skills
async def generate_about_me(data: dict) ->dict:
    resume_str = json.dumps(data, indent=2, ensure_ascii=False)

    prompt = f"""
        You are an expert AI recruiter and interview assistant and also professional About me section writer.
        Your task is to analyze a candidate's resume data (provided in JSON format) and return a fully structured summary for use in an automated mock interview platform.
        This must include:
        - A self-introduction for one para 
        - An inferred job role (based on skills + projects)
        - A mapping to a predefined interview framework
        - A filtered list of skills strictly relevant to the inferred role
        ---
        INPUT: Candidate Resume (JSON format):
        {resume_str}
        ---
        TASK 1: Analyze the resume to infer the best-fit job role.
        - Use projects, achievements, and technical tools to infer a role
        - Do NOT rely only on job title or education
        - The role must match actual experience — not assumed interest or background
        - If multiple roles are possible, choose the most prominent one and provide a justification for the choice
        - role name and interview name are same in this case
        ---
        TASK 2: Return a 2.5–3 minute self-introduction written in **first-person** ("I", "me") that includes:
        - My name and current job/role (inferred or mentioned)
        - Key technologies, frameworks, or tools I use
        - Notable projects and their outcomes
        - My motivation, values, and what drives me professionally
        - Why I’m a strong fit for the inferred role and a potential employer
        ---
        TASK 3: Return only the tools, frameworks, platforms, or technologies that are **highly relevant to the inferred role**.
        - Extract tools or technologies only — do NOT include category labels like "UI Design:", "UX Research:" etc.
        - Flatten any grouped skills into a plain list (e.g., "Figma", not "UI Design: Figma")
        - Exclude soft skills, outdated tech, or general-purpose methods like "Design Thinking", "Agile", "User Flows"
        - Return a clean list of only actionable and relevant tools a recruiter would expect for the role
        ---
        TASK 4: Match the inferred role against this interview framework:
        {{
        "interviews": [
            {{
            "interview_name": "Software Engineering",
            "positions": ["Frontend Developer", "Backend Developer", "Mobile App Developer"]
            }},
            {{
            "interview_name": "Marketing & Content",
            "positions": ["SEO Analyst", "Content Writer", "Brand Strategist"]
            }},
            {{
            "interview_name": "Finance & Accounting",
            "positions": ["Accountant", "Finance Analyst", "Payroll Specialist"]
            }},
            {{
            "interview_name": "Design & UX",
            "positions": ["UI Designer", "UX Researcher", "Graphic Designer"]
            }},
            {{
            "interview_name": "HR & Talent",
            "positions": ["HR Generalist", "Recruiter", "People Ops"]
            }},
            {{
            "interview_name": "Customer Experience",
            "positions": ["Support Agent", "Client Success Manager"]
            }},
            {{
            "interview_name": "Education & Learning",
            "positions": ["Instructor", "Learning Designer", "Academic Coordinator"]
            }},
            {{
            "interview_name": "Healthcare Roles",
            "positions": ["Medical Assistant", "Health Support Specialist"]
            }},
            {{
            "interview_name": "Logistics & Operations",
            "positions": ["Procurement Manager", "Inventory Coordinator", "Operations Associate"]
            }}
        ]
        }}

        Matching rules:
        - Match `role_name` to one of the `positionName` values only **if it is an exact or strong semantic match** (e.g., "Frontend Developer" ↔ "Frontend Engineer")
        - Do not try to guess or approximate a position — be precise
        --
        TASK 5: Return ONLY this JSON object (no markdown, no explanations):
        {{
        "about_me": "<the self-introduction>",
        "role_name": "<inferred best-fit job role>",
        "skills": ["<only tools, platforms, or technologies relevant to this role>", "..."],
        "interviewDetail": "<what this interview is designed to assess>",
        "positionName": "<matched or inferred position title>",
        "positionDetail": "<what this position focuses on: tech, business, etc.>",
        "position_name": "<exact name to store this position>"
        }}
        ---
        STRICT OUTPUT RULES:
        - Respond ONLY with the valid JSON object
        - DO NOT include markdown formatting, comments, or extra text
        - The JSON must be parseable and appear ONLY on the final line
        """
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    

    payload = {
        "model": "gpt-4-turbo",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 600,
        "temperature": 0.7,
    }

    try:
        async with httpx.AsyncClient(timeout=150) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"].strip()
        print("RAW content from OpenAI:\n", content)

        result= extract_json_from_llm(content)
        
        # # Extract final JSON block using regex
        # match = re.search(r'\{[\s\S]+\}$', content)
        # if not match:
        #     raise ValueError("No valid JSON object found in OpenAI response.")

        # json_block = match.group()
        # print("Extracted JSON block:\n", json_block)

        # # Parse safely
        # result_json = json.loads(json_block)
        result_json = result
        print("----------------\n",result)
        if not isinstance(result_json, dict):
            raise ValueError("Parsed result is not a dictionary")

        about_me = result_json.get("about_me", "").replace('\n\n', ' ').replace('\n', ' ')
        role_name = result_json.get("role_name", "")
        skills = result_json.get("skills", [])
        interview_detail = result_json.get("interviewDetail", "")
        position_name = result_json.get("positionName", "")
        position_detail = result_json.get("positionDetail", "")

        # Defensive checks
        if not all([role_name, position_name]):
            raise ValueError("Missing critical fields from AI result")

        print("Cleaned About Me:\n", about_me)

        #Run core logic
        result = process_interview(
            role_name,
            interview_detail,
            position_name,
            position_detail,
            skills
        )
        print("Final Interview Result:\n", result)
        return {
            "about_me": about_me,
        }

    except Exception as e:
        return {"error": str(e)}