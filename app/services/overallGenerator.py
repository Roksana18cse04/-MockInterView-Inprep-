from typing import List
import requests
import os

def generate_ai_feedback(prompt: str) -> str:
    """Generate feedback using an AI model based on the provided prompt."""
    # OpenRouter API URL and your API Key
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")  # Set your OpenRouter API key as an environment variable

    # Step 2: OpenRouter API call
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {openrouter_api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "openai/gpt-3.5-turbo",  
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 300,
        "top_p": 1.0,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()  # Raise an error for bad responses

    return response.json()["choices"][0]["message"]["content"]

# Generate prompt for each section
# --------------------------------------------------
def build_section_prompt(section_name: str, feedbacks: List[str]) -> str:
    prompt = (
        f"You are a professional interview coach.\n\n"
        f"Below are feedback entries from several interviews focused on {section_name}.\n"
        f"Please summarize the overall {section_name.lower()} performance across all entries.\n"
        f"Identify recurring strengths, common issues, and suggest 1–2 actionable tips for improvement.\n\n"
    )

    for idx, feedback in enumerate(feedbacks, 1):
        prompt += f"Feedback {idx}: {feedback}\n"

    prompt += f"\nProvide a concise and professional summary of the candidate's {section_name.lower()} performance."
    return prompt

# Generate feedback for each section
# --------------------------------------------------
def make_feedbacks_and_scores(data):
    # Extract feedbacks only (no scores)
    articulation_feedbacks = [a.Articulation.feedback for a in data]
    behavioural_feedbacks = [a.Behavioural_Cue.feedback for a in data]
    problem_feedbacks = [a.Problem_Solving.feedback for a in data]

    # Build prompts (no scores)
    articulation_prompt = build_section_prompt("Articulation", articulation_feedbacks)
    behavioural_prompt = build_section_prompt("Behavioural Cue", behavioural_feedbacks)
    problem_prompt = build_section_prompt("Problem Solving", problem_feedbacks)

    # calculate average scores
    articulation_score=round(sum(a.Articulation.score for a in data) / len(data) )
    behavioural_score=round( sum(a.Behavioural_Cue.score for a in data) / len(data) )
    problem_score=round( sum(a.Problem_Solving.score for a in data) / len(data) )
    inprep_score=round( sum(a.Inprep_Score.total_score for a in data) / len(data) )
    overall_score=round( (articulation_score+ behavioural_score+ problem_score+inprep_score) / 4 )

    # generate AI feedbacks
    articulation_feedback= generate_ai_feedback(articulation_prompt)
    behavioural_feedback= generate_ai_feedback(behavioural_prompt)
    problem_feedback= generate_ai_feedback(problem_prompt)
    
    # Generate overall feedback summary
    suggestion_prompt = (
        "You are a professional interview coach.\n\n"
        "Below is interview feedback in three categories:\n\n"
        f"Articulation Feedback:\n{articulation_feedback}\n\n"
        f"Behavioural Cue Feedback:\n{behavioural_feedback}\n\n"
        f"Problem Solving Feedback:\n{problem_feedback}\n\n"
        "Based on the above, gives 2–3 clear, practical suggestions the candidate should focus on to improve their interview performance. "
        "Be concise and actionable."
    )
    suggestion_feedback = generate_ai_feedback(suggestion_prompt)
    
    return {
        "overall_score": overall_score,
        "articulation": {
            "feedback": articulation_feedback,
            "score": articulation_score
        },
        "behavioural cue": {
            "feedback": behavioural_feedback,
            "score": behavioural_score
        },
        "problem solving": {
            "feedback": problem_feedback,
            "score": problem_score
        },
        "inprep_score": inprep_score,    
        "what can i do better": suggestion_feedback
    }

# Prompt Builder
# ---------------------
# def make_prompt_and_score(data) -> str:
#     prompt = (
#         "You are an expert mock interview coach. Below are multiple interview assessments.\n"
#         "Each includes articulation, behavioral cues, and problem-solving feedback.\n"
#         "Summarize the candidate’s overall performance, highlighting strengths, weaknesses,\n"
#         "and suggest 2-3 actionable tips for improvement. Use a professional and constructive tone.\n\n"
#     )
#     articulation_sum=0
#     behavioral_sum=0
#     problem_solving_sum=0
#     inprep_sum=0
#     for i, a in enumerate(data, 1):
#         prompt += f"Assessment {i}:\n"
#         prompt += f"- Articulation (Score: {a.Articulation.score}): {a.Articulation.feedback}\n"
#         prompt += f"- Behavioural Cue (Score: {a.Behavioural_Cue.score}): {a.Behavioural_Cue.feedback}\n"
#         prompt += f"- Problem Solving (Score: {a.Problem_Solving.score}): {a.Problem_Solving.feedback}\n"
#         prompt += f"- Inprep Score: {a.Inprep_Score.total_score}\n\n"

#         articulation_sum += a.Articulation.score
#         behavioral_sum += a.Behavioural_Cue.score
#         problem_solving_sum += a.Problem_Solving.score
#         inprep_sum += a.Inprep_Score.total_score

#     prompt += "Now generate a professional and detailed overall feedback summary for this candidate."
#     avg_articulation = articulation_sum / len(data)
#     avg_behavioral = behavioral_sum / len(data)
#     avg_problem_solving = problem_solving_sum / len(data)
#     avg_inprep = inprep_sum / len(data)
#     overall_score = (avg_articulation + avg_behavioral + avg_problem_solving + avg_inprep) / 4

#     return {
#         "prompt": prompt,
#         "overall_score": overall_score,
#         "articulation": avg_articulation,
#         "behavioral cue": avg_behavioral,
#         "problem solving": avg_problem_solving,
#         "inprep score": avg_inprep,
#     }


