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

# ------------------ API FETCH HELPERS ------------------

# def fetch_interviews() -> List[dict]:
#     resp = requests.get(ALL_INTERVIEW_URL, timeout=30)
#     resp.raise_for_status()
#     return resp.json().get("data", [])

# def fetch_positions(interview_id: str) -> List[dict]:

#     url = f"https://ai-interview-server-s2a5.onrender.com/api/v1/positions/getAllPositions?interviewId={interview_id}"
#     resp = requests.get(url, timeout=30)
#     print("fetch position---------------", resp)
#     resp.raise_for_status()
#     return resp.json().get("data", [])

# # ------------------ FUZZY MATCH HELPERS ------------------

# def match_interview_name(role_name: str, interviews: List[dict]):
#     interview_names = [i["interview_name"] for i in interviews]
#     match = process.extractOne(role_name, interview_names)
#     if match and match[1] >= 85:
#         matched_interview = interviews[match[2]]
#         return True, matched_interview["_id"], matched_interview["interview_name"]
#     return False, None, None

# def match_position_name(position_name: str, interview_id: str, positions: List[dict]) -> Tuple[bool, str, str]:
#     matched_positions = [p for p in positions if p.get("interview_id") == interview_id]
#     pos_names = [pos["questionBank_name"] for pos in matched_positions]
#     match = process.extractOne(position_name, pos_names)
#     if match and match[1] >= 85:
#         matched_position = matched_positions[match[2]]
#         return True, matched_position["_id"], matched_position["questionBank_name"]
#     return False, None, position_name

# # ------------------ UPSERT INTERVIEW + POSITION ------------------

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
#     return resp.status_code == 200

# def match_or_create_interview(role_name: str, interview_detail: str) -> Tuple[bool, str, str, str]:

#     interviews = fetch_interviews()
#     is_matched, interview_id, interview_name = match_interview_name(role_name, interviews)
#     print(f"interview match info: interview_id={interview_id} and interview_name={interview_name}")
#     print("role based on cv--------", role_name)

#     if is_matched:
#         return True, interview_id, interview_name, "matched"
    
#     interview_name = role_name.strip()
#     payload = {
#         "interview_name": interview_name,
#         "description": interview_detail
        
#     }

#     # Send 'data' field as a JSON string in form-data
#     files = {
#         'data': (None, json.dumps(payload), 'application/json'),
#     }

#     try:
#         resp = requests.post(
#             "https://ai-interview-server-s2a5.onrender.com/api/v1/positions/create_mock_interview_by_Ai",
#             files=files
#         )
#         resp.raise_for_status()
#         result = resp.json()

#         if not result.get("success"):
#             raise ValueError("Interview creation failed")

#         created_interview = result["body"]
#         interview_id = created_interview["_id"]
#         interview_name = created_interview["interview_name"]
#         print("Interview created successfully.")
#         print("Interview ID:", interview_id)
#         print("Interview Name:", interview_name)

#     except requests.exceptions.HTTPError as http_err:
#         print("🚨 Error creating interview:", http_err)
#         print("Response content:", resp.text)
#         raise


# def match_or_create_position(
#     position_name: str,
#     interview_id: str,
#     position_detail: str,
#     skills: List[str],
#     question_type: str = "Multiple Choice"
# ) -> Tuple[bool, str, str, str]:
#     positions = fetch_positions(interview_id)


#     print("positions---------", positions)
#     is_matched, position_id, position_name = match_position_name(position_name, interview_id, positions)
#     print(f"position match info: position_id={position_id} and position_name={position_name}")

#     if is_matched:
#         updated = update_position_skills(position_id, skills)
#         return True, position_id, position_name, "matched_and_updated" if updated else "matched"

#     # Prepare the form-data payload
#     payload = {
#         "interview_id": interview_id,
#         "questionBank_name": position_name.strip(),
#         "duration": "45",  # Must be string for form-data
#         "difficulty_level": "Beggener",
#         "question_Type": question_type,
#         "description": position_detail.strip(),
#         "what_to_expect": json.dumps(skills)  # Send skills as JSON string
#     }

#     # Convert to form-data fields
#     files = {
#         'data': (None, json.dumps(payload), 'application/json')
#     }

#     try:
#         resp = requests.post(
#             "https://ai-interview-server-s2a5.onrender.com/api/v1/positions/create_question_bank_by_Ai",
#             files=files
#         )
#         resp.raise_for_status()
#         result = resp.json()
#         if not result.get("success"):
#             raise ValueError("Position creation failed")

#         created_position = result["body"]
#         position_id = created_position["_id"]
#         position_name = created_position["questionBank_name"]
#         return False, position_id, position_name, "created"
    
#     except Exception as e:
#         print(f"🚨 Error creating position: {e}")
#         raise

# # ------------------ MAIN PIPELINE PROCESS ------------------

# def process_interview(
#     role_name: str,
#     interview_detail: str,
#     position_name: str,
#     position_detail: str,
#     skills: List[str]
# ) -> dict:
#     # Step 1: Match or create interview
#     interview_matched, interview_id, interview_name, interview_status = match_or_create_interview(
#         role_name, interview_detail
#     )

#     # Step 2: Match or create position
#     position_matched, position_id, position_name, position_status = match_or_create_position(
#         position_name, interview_id, position_detail, skills
#     )

#     print(f"\nFinal Result:")
#     print(f"Interview: {interview_status} | ID: {interview_id}, Name: {interview_name}")
#     print(f"Position: {position_status} | ID: {position_id}, Name: {position_name}")
#     return {
#         "interview": {
#             "matched": interview_matched,
#             "id": interview_id,
#             "name": interview_name,
#             "status": interview_status
#         },
#         "position": {
#             "matched": position_matched,
#             "id": position_id,
#             "name": position_name,
#             "status": position_status
#         }
#     }
# ------------------ FETCH HELPERS ------------------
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
    matched_positions = [p for p in positions if p.get("interview_id") == interview_id]
    pos_names = [pos["questionBank_name"] for pos in matched_positions]
    match = process.extractOne(position_name, pos_names)
    if match and match[1] >= 85:
        matched_position = matched_positions[match[2]]
        return True, matched_position["_id"], matched_position["questionBank_name"]
    return False, None, position_name

# ------------------ UPSERT INTERVIEW + POSITION ------------------
def update_position_skills(position_id: str, skills: List[str]) -> bool:
    payload = {"what_to_expect": skills}
    files = {
        'data': (None, json.dumps(payload), 'application/json'),
    }
    resp = requests.post(
        f"https://ai-interview-server-s2a5.onrender.com/api/v1/positions/update_question_bank_by_ai?question_bank_id={position_id}",
        files=files
    )
    resp.raise_for_status()
    return resp.status_code == 200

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
    payload = {
        "interview_id": interview_id,
        "questionBank_name": position_name.strip(),
        "duration": "45",
        "difficulty_level": "Beggener",
        "question_Type": question_type,
        "description": position_detail.strip(),
        "what_to_expect": json.dumps(skills)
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

        if position_matched:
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
        """        Marzia Sultana
        📞 Phone: +8801XXXXXXXXX
        ✉️ Email: marzia.sultana@email.com
        📍 Address: Dhaka, Bangladesh
        💼 LinkedIn: linkedin.com/in/marzia-sultana
        🗂️ Portfolio (optional): marziasultana.com

        Career Objective
        Motivated and detail-oriented Human Resources professional with over [X] years of experience in recruitment, employee relations, performance management, and HR operations. Seeking to contribute my expertise in HR strategy and employee engagement to a dynamic organization where growth and innovation are valued.

        Professional Experience
        HR Executive
        ABC Corporation Ltd., Dhaka
        Jan 2021 – Present

        Managed end-to-end recruitment for mid to senior-level positions.

        Coordinated onboarding and orientation for new hires.

        Implemented HR policies and ensured compliance with labor laws.

        Conducted performance appraisals and managed employee grievances.

        Assisted in organizing training and development programs.

        HR Assistant
        XYZ Group, Dhaka
        Aug 2018 – Dec 2020

        Supported daily HR operations including attendance, leave, and payroll.

        Maintained employee records and HR databases.

        Assisted in employee engagement and welfare initiatives.

        Educational Background
        Master of Business Administration (MBA) in Human Resource Management
        University of Dhaka | 2018

        Bachelor of Business Administration (BBA) in Management Studies
        North South University | 2016

        Key Skills
        Recruitment & Talent Acquisition

        Performance Management

        Employee Relations

        HR Policy & Compliance

        Training & Development

        HRIS & Payroll Systems

        Communication & Interpersonal Skills

        Conflict Resolution

        Certifications
        Certified HR Professional – BDJobs Training Institute (2022)

        Workshop on Labor Law & HR Compliance – BASIS (2021)

        Languages
        Bengali (Native)

        English (Fluent)"""
    )

    print("🔍 Processing interview generation...\n")
    result = generate_about_me(data)
    print("\n📊 Final Result =======================")
    print(json.dumps(result))
