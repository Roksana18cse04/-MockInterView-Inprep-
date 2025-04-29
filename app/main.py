# app/main.py
from fastapi import FastAPI
from app.core.config import config  # Import configuration settings
from app.api.v1.endpoints.resume_extract_routes import resume_router as resume_extract_router
from app.api.v1.endpoints.video_process import router as video_router
from app.api.v1.endpoints.q_generator import router as q_generator_router
from app.api.v1.endpoints.problem_solving_feedback import router as problem_solving_feedback_router

app = FastAPI()

# Include the video conversion router
app.include_router(resume_extract_router,prefix="/api/v1/extract-resume", tags=["Resume Parser"])

app.include_router(video_router, prefix="/api/v1/video_process", tags=["video-process"])

# Question Generator router
app.include_router(q_generator_router, prefix="/api/v1/q_generator", tags=["question-generator"])

# Problem Solving Feedback
app.include_router(problem_solving_feedback_router, prefix="/api/v1/problem-solving-feedback-generator", tags=['problem-solving-feedback'])

@app.get("/")
def read_root():
    return {"message": f"Welcome to the {config.PROJECT_NAME} API", "version": config.VERSION}
