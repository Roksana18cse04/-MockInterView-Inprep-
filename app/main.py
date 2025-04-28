# app/main.py
from fastapi import FastAPI
from app.core.config import config  # Import configuration settings
from app.api.v1.endpoints.resumeExtract import resume_router as resumeExtract_router
from app.api.v1.endpoints.video_process import router as video_router
from app.api.v1.endpoints.q_generator import router as q_generator_router

app = FastAPI()

# Include the video conversion router
app.include_router(resumeExtract_router,prefix="/api/v1/extract_resume",tags=["resume-extract"])
app.include_router(video_router, prefix="/api/v1/video_process", tags=["video-process"])

# Question Generator router
app.include_router(q_generator_router, prefix="/api/v1/q_generator", tags=["question-generator"])

@app.get("/")
def read_root():
    return {"message": f"Welcome to the {config.PROJECT_NAME} API", "version": config.VERSION}
