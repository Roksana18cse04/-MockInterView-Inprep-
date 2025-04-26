# routes/routes.py

from fastapi import APIRouter
from app.models.request import FeedbackData, FeedbackScore
from app.services.suggessionScore import calculate_mock_interview_score, generate_overall_feedback  # Import functions

router = APIRouter()

@router.post("/calculate_score")
async def calculate_score(data: FeedbackScore):
    # Call the service function to calculate the total score
    return calculate_mock_interview_score(data)

@router.post("/generate_feedback")
async def generate_feedback(data: FeedbackData):
    # Call the service function to generate overall feedback
    return generate_overall_feedback(data)
