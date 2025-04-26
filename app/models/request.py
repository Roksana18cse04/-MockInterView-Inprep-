# app/models/request.py
from pydantic import BaseModel
from typing import Optional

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