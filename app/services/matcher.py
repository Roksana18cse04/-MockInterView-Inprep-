from sentence_transformers import SentenceTransformer, util
from typing import List, Tuple

model = SentenceTransformer('all-MiniLM-L6-v2', device='cuda')  # load once globally for reuse

def get_semantic_new_skills(old_skills: list, cv_skills: list, threshold: float = 0.75) -> list:

    old_embeddings = model.encode(old_skills, convert_to_tensor=True)
    cv_embeddings = model.encode(cv_skills, convert_to_tensor=True)

    new_skills = []
    for i, skill in enumerate(cv_skills):
        similarity = util.cos_sim(cv_embeddings[i], old_embeddings)
        max_score = similarity.max().item()
        if max_score < threshold:
            new_skills.append(skill)

    return new_skills

def get_exact_new_skills(old_skills: list, cv_skills: list) -> list:
    """Return skills in cv_skills that are not exactly in old_skills"""
    return [skill for skill in cv_skills if skill not in old_skills]


def find_new_skills(old_skills: list, cv_skills: list, use_semantic: bool = True, threshold: float = 0.75) -> list:
    if use_semantic:
        return get_semantic_new_skills(old_skills, cv_skills, threshold)
    else:
        return get_exact_new_skills(old_skills, cv_skills)


# old = ['Figma', 'Adobe XD', 'Sketch', 'User interviews', 'Usability testing', 'HTML', 'CSS', 'JavaScript', 'Design Thinking']
# cv = ['Figma', 'Adobe XD', 'Sketch', 'User interviews', 'Usability testing', 'Personas', 'InVision', 'Marvel', 'Axure', 'HTML', 'CSS', 'JavaScript']

# print("🔹 Exact match new skills:")
# print(get_exact_new_skills(old, cv))

# print("\n🔹 Semantic new skills:")
# print(get_semantic_new_skills(old, cv))

# print("\n🔹 Using unified function (semantic):")
# print(find_new_skills(old, cv, use_semantic=True))


def match_interview_name(role_name: str, interviews: List[dict], threshold: float = 0.75) -> Tuple[bool, str, str]:
    interview_names = [i["interview_name"] for i in interviews]
    query_embedding = model.encode(role_name, convert_to_tensor=True)
    choices_embeddings = model.encode(interview_names, convert_to_tensor=True)

    similarities = util.cos_sim(query_embedding, choices_embeddings)[0]
    max_score = similarities.max().item()
    best_index = similarities.argmax().item()

    if max_score >= threshold:
        matched = interviews[best_index]
        return True, matched["_id"], matched["interview_name"]
    return False, None, None

def match_position_name(position_name: str, positions: List[dict], threshold: float = 0.70) -> Tuple[bool, str, str]:
    pos_names = [p["questionBank_name"] for p in positions]
    query_embedding = model.encode(position_name, convert_to_tensor=True)
    pos_embeddings = model.encode(pos_names, convert_to_tensor=True)

    similarities = util.cos_sim(query_embedding, pos_embeddings)[0]
    max_score = similarities.max().item()
    best_index = similarities.argmax().item()

    if max_score >= threshold:
        matched = positions[best_index]
        print("-----------",matched)
        return True, matched["_id"], matched["questionBank_name"]
    return False, None, position_name

