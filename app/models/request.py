# app/models/request.p
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from typing import Any, Dict, List, Optional




class InputData(BaseModel):
    question: str
    transcript: str
    expected_answer: Optional[str] = None
    
class Config:
    schema_extra = {
        "example": {
            "question": "How would you solve this coding problem?",
            "transcript": "First, I would analyze the requirements. Then I would..."
        }
    }

class FeedbackScore(BaseModel):
    articulation_score: int  # e.g., 1 to 100
    behavioral_score: int  # e.g., 1 to 100
    problem_solving_score: int  # e.g., 1 to 100

class FeedbackData(BaseModel):
    articulation_feedback: str
    behavioral_feedback: str
    problem_solving_feedback: str

class FBlock(BaseModel):
    feedback: str
    score: float

class InprepScore(BaseModel):
    total_score: float

class Assessment(BaseModel):
    Articulation: FBlock
    Behavioural_Cue: FBlock
    Problem_Solving: FBlock
    Inprep_Score: InprepScore
    Content_Score: float  

