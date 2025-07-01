import os
import re
import json
import requests
import httpx
from typing import List, Tuple
from rapidfuzz import process
from dotenv import load_dotenv
# Load environment variables from .env file
load_dotenv(override=True)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ALL_INTERVIEW_URL = "https://ai-interview-server-s2a5.onrender.com/api/v1/positions/getAllInterviews"
ALL_POSITIONS_URL = "https://ai-interview-server-s2a5.onrender.com/api/v1/positions/getAllPositions"


def fetch_interviews() -> List[dict]:
    resp = requests.get(ALL_INTERVIEW_URL, timeout=30)
    resp.raise_for_status()
    return resp.json().get("data", [])

def fetch_positions(interview_id: str) -> List[dict]:
    url = f"https://ai-interview-server-s2a5.onrender.com/api/v1/positions/getAllPositions?interviewId={interview_id}"
    resp = requests.get(url, timeout=30)
    print("fetch position---------------", resp)
    resp.raise_for_status()
    return resp.json().get("data", [])

# ------------------ FUZZY MATCH HELPERS ------------------
def match_interview_name(role_name: str, interviews: List[dict]):
    interview_names = [i["interview_name"] for i in interviews]
    match = process.extractOne(role_name, interview_names)
    if match and match[1] >= 85:
        matched_interview = interviews[match[2]]
        return True, matched_interview["_id"], matched_interview["interview_name"]
    return False, None, None

def match_position_name(position_name: str, interview_id: str, positions: List[dict]) -> Tuple[bool, str, str]:
    pos_names = [pos["questionBank_name"] for pos in positions]
    match = process.extractOne(position_name, pos_names)
    if match and match[1] >= 65:
        matched_position = positions[match[2]]
        return True, matched_position["_id"], matched_position["questionBank_name"]
    return False, None, position_name

#------------------ UPSERT INTERVIEW + POSITION ------------------
# def update_position_skills(position_id: str, skills: List[str]) -> bool:
#     payload = {"what_to_expect": skills}
#     files = {
#         'data': (None, json.dumps(payload), 'application/json'),
#     }
#     resp = requests.post(
#         f"https://ai-interview-server-s2a5.onrender.com/api/v1/positions/update_question_bank_by_ai?question_bank_id={position_id}",
#         files=files
#     )
#     resp.raise_for_status()
#     print(f"-------------------",resp)
#     return resp.status_code == 200


import requests
import json
from typing import List

def fix_stringified_list(input_list: List) -> List[str]:
    # Handles: ['["item1", "item2"]'] → ["item1", "item2"]
    if len(input_list) == 1 and isinstance(input_list[0], str) and input_list[0].startswith("["):
        try:
            return json.loads(input_list[0])
        except json.JSONDecodeError:
            pass
    return input_list

def update_position_skills(position_id: str, new_skills: List[str]) -> bool:
    try:
        # Step 1: Fetch current position data
        get_resp = requests.get(
            f"https://ai-interview-server-s2a5.onrender.com/api/v1/positions/getAllPositions?position_id={position_id}",
            timeout=10
        )
        get_resp.raise_for_status()
        existing_data = get_resp.json()
        current_skills = existing_data.get("body", {}).get("what_to_expect", [])

        # ✅ Fix stringified lists
        current_skills = fix_stringified_list(current_skills)
        new_skills = fix_stringified_list(new_skills)

        # Step 2: Normalize and deduplicate (case-insensitive)
        blacklist = {"", "blue", "red", "green"}
        current_clean = {s.strip().lower(): s.strip() for s in current_skills if isinstance(s, str) and s.strip()}
        new_clean = {
            s.strip().lower(): s.strip()
            for s in new_skills
            if isinstance(s, str) and s.strip().lower() not in blacklist
        }

        # Step 3: Append only truly new ones
        truly_new = [v for k, v in new_clean.items() if k not in current_clean]

        if not truly_new:
            print("✅ No new skills to add.")
            return True  # Nothing to update

        merged_skills = list(current_clean.values()) + truly_new

        # Step 4: Push update
        payload = {"what_to_expect": merged_skills}
        post_resp = requests.post(
            f"https://ai-interview-server-s2a5.onrender.com/api/v1/positions/update_question_bank_by_ai?question_bank_id={position_id}",
            json=payload,
            timeout=10
        )
        post_resp.raise_for_status()
        return post_resp.status_code == 200

    except requests.RequestException as e:
        print(f"❌ Error updating skills: {e}")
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
        "https://ai-interview-server-s2a5.onrender.com/api/v1/positions/create_mock_interview_by_Ai",
        files=files
    )
    resp.raise_for_status()
    result = resp.json()
    created_interview = result["body"]
    return created_interview["_id"], created_interview["interview_name"]

def create_position(position_name: str, interview_id: str, position_detail: str, skills: List[str], question_type: str = "Multiple Choice") -> Tuple[str, str]:
    cleaned_skills = fix_stringified_list(skills)
    payload = {
        "interview_id": interview_id,
        "questionBank_name": position_name.strip(),
        "duration": "45",
        "difficulty_level": "Beggener",
        "question_Type": question_type,
        "description": position_detail.strip(),
        "what_to_expect": json.dumps(cleaned_skills)
    }
    files = {
        'data': (None, json.dumps(payload), 'application/json')
    }
    resp = requests.post(
        "https://ai-interview-server-s2a5.onrender.com/api/v1/positions/create_question_bank_by_Ai",
        files=files
    )
    resp.raise_for_status()
    result = resp.json()
    created_position = result["body"]
    return created_position["_id"], created_position["questionBank_name"]

# ------------------ MAIN PIPELINE PROCESS ------------------
def process_interview(
    role_name: str,
    interview_detail: str,
    position_name: str,
    position_detail: str,
    skills: List[str]
) -> dict:
    # Step 1: Try to match interview
    interviews = fetch_interviews()
    interview_matched, interview_id, interview_name = match_interview_name(role_name, interviews)

    if interview_matched:
        # Step 2: Try to match position inside matched interview
        positions = fetch_positions(interview_id)
        position_matched, position_id, position_name = match_position_name(position_name, interview_id, positions)

        if position_matched==True:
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

    print(f"\n📊 Final Result:")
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
def generate_about_me(data: dict) -> dict:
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

        🔹 INPUT: Candidate Resume (JSON format):

        {resume_str}

        ---

        🔹 TASK 1: Analyze the resume to infer the best-fit job role.

        - Use **projects, achievements, and technical skills** to determine the true role.
        - Do NOT rely only on the job title or education.
        - Be strict: the role must reflect the **actual functional experience** of the candidate.

        ---

        🔹 TASK 2: Return a 2.5–3 minute self-introduction written in **first-person** ("I", "me") that includes:
        - My name and current job/role (inferred or mentioned)
        - Key technologies, frameworks, or tools I use
        - Notable projects and their outcomes
        - My motivation, values, and what drives me professionally
        - Why I’m a strong fit for the inferred role and a potential employer

        ---

        🔹 TASK 3: Return only the skills that are **highly relevant to the inferred role**.
        - Given the full skill list in the resume, return a filtered version
        - Exclude general-purpose, outdated, or unrelated skills
        - Only include those that a recruiter would expect for this job

        ---

        🔹 TASK 4: Match the inferred role against this interview framework:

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

        - Try to match either the inferred role to an `interview_name`, or to a `position` under that interview.

        ---

        🔹 TASK 5: Return ONLY this JSON object (no markdown, no explanations):

        {{
        "about_me": "<the self-introduction>",
        "role_name": "<inferred best-fit job role>",
        "skills": ["<only role-specific skills>", "..."],
        "interviewName": "<matched interview name>",
        "interviewDetail": "<what this interview is designed to assess>",
        "positionName": "<matched or inferred position title>",
        "positionDetail": "<what this position focuses on: tech, business, etc.>",
        "position_name": "<exact name to store this position>"
        }}

        ---

        ⚠️ STRICT OUTPUT RULES:
        - Respond ONLY with the valid JSON object
        - DO NOT include markdown formatting, comments, or extra text
        - The JSON must be parseable and appear ONLY on the final line
        """


   

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    

    payload = {
        "model": "gpt-4",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 600,
        "temperature": 0.7,
    }

    try:
        with httpx.Client(timeout=150) as client:
            response = client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
            response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"].strip()

        # Try to extract JSON object from the response
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            result_json = json.loads(match.group())
            about_me = result_json.get("about_me", "")
            role_name = result_json.get("role_name", "")
            skills = result_json.get("skills", [])
            interview_name = result_json.get("interviewName", "")
            interview_detail = result_json.get("interviewDetail", "")
            position_name = result_json.get("positionName", "")
            position_detail = result_json.get("positionDetail", "")
        else:
            # If not JSON, treat the whole content as about_me
            about_me = content

        # Remove unwanted newlines
        about_me = about_me.replace('\n\n', ' ').replace('\n', ' ')
        result = process_interview(interview_name, interview_detail, position_name, position_detail, skills)
        print("----------", result)
        
        return  {
            "about_me": about_me,
        } 

    except Exception as e:
        print(f"Error: {e}")
        



if __name__ == "__main__":
    data = (
        """        
        Roksana Akter
        UI/UX Designer
        Email: roksana@example.com | Phone: +8801XXXXXXXXX | LinkedIn: linkedin.com/in/roksanaakter | Portfolio: roksana.design
        Summary
        Creative and detail-oriented UI/UX designer with 3+ years of experience designing user-centric digital experiences. Skilled in user research, wireframing, prototyping, and visual design to deliver impactful solutions. Passionate about bridging the gap between user needs and business goals.
        Skills
        UI Design: Figma, Adobe XD, Sketch UX Research: User interviews, Usability testing, Personas
        Prototyping: InVision, Marvel, Axure
        Frontend basics: HTML, CSS, JavaScript (optional but adds value)
        Design Thinking, Agile methodologies
        Wireframing & User Flows
        Professional Experience
        UI/UX Designer
        Tech Solutions Ltd — Dhaka, Bangladesh
        Jan 2022 – Present
        Designed intuitive UI for web and mobile apps, improving user satisfaction by 30%.
        Conducted user research and usability testing to identify pain points and refine designs.
        Collaborated closely with developers to ensure pixel-perfect implementation.
        Led redesign of company website resulting in 25% increase in user engagement.
        Junior UX Designer
        Creative Labs — Dhaka, Bangladesh
        Jun 2020 – Dec 2021
        Created wireframes, user flows, and prototypes for client projects.
        Assisted in running A/B testing and analyzed user behavior data.
        Participated in brainstorming sessions with cross-functional teams.
        Education
        Bachelor of Science in Computer Science
        University of Dhaka
        2016 – 2020
        Projects
        E-commerce Mobile App Redesign
        Led end-to-end UI/UX design for a mobile shopping app, improving conversion rate by 20%.
        Created user personas, wireframes, prototypes, and conducted usability testing.
        Health Tracking Dashboard
        Designed a dashboard for tracking fitness data, focusing on simplicity and data visualization.
        Used Figma to deliver interactive prototypes for stakeholder reviews.
        Certifications
        Google UX Design Professional Certificate
        Interaction Design Foundation: User Research
        Languages
        English (Fluent)
        Bengali (Native)

        """
    )

    print("🔍 Processing interview generation...\n")
    result = generate_about_me(data)
    print("\n📊 Final Result =======================")
    print(json.dumps(result))
