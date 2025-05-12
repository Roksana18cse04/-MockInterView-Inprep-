# app/models/request.p
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, RootModel, ConfigDict
from typing import Any, Dict, List, Optional




class InputData(BaseModel):
    question: str
    transcript: str
    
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


class Address(BaseModel):
    street: Optional[str]
    city: Optional[str]
    state: Optional[str]
    postal_code: Optional[str]
    country: Optional[str]

class Project(BaseModel):
    Project_name: Optional[str] = Field(None, alias="Project name")
    Project_description: Optional[str] = Field(None, alias="Project description")
    technologies: Optional[List[str]]

class Education(BaseModel):
    degree: Optional[str]
    institution: Optional[str]
    major_field: Optional[str]
    education_level: Optional[str]
    start_date: Optional[str]
    completion_date: Optional[str]
    gpa: Optional[str]
    gpa_scale: Optional[str]

class Training(BaseModel):
    Training_Name: Optional[str] = Field(None, alias="Training Name")
    Organization: Optional[str]
    Date: Optional[str]

class ResumeData(BaseModel):
    summary: Optional[str]
    name: Optional[str]
    Date_Of_Birth: Optional[str] = Field(None, alias="Date Of Birth")
    email: Optional[str]
    git_hub: Optional[str] = Field(None, alias="git-hub")
    phone: Optional[str]
    address: Optional[Address]
    linkedIn: Optional[str]
    technical_skills: Optional[List[str]]
    soft_skills: Optional[List[str]]
    projects: Optional[List[Project]]
    education: Optional[List[Education]]
    experience: Optional[List[Any]]
    languages: Optional[List[Any]]
    certifications: Optional[List[Any]]
    training: Optional[List[Training]]
    model_config = ConfigDict(extra="allow")