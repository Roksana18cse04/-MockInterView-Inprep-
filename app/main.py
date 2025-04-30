# app/main.py
from fastapi import FastAPI
from app.core.config import config  # Import configuration settings
from app.api.v1.endpoints.resume_extract_routes import resume_router as resume_extract_router
from app.api.v1.endpoints.video_process import router as video_router
from app.api.v1.endpoints.q_generator import router as q_generator_router
from app.api.v1.endpoints.overall_generator import router as overall_generator_router
import os
import uvicorn

from dotenv import load_dotenv
load_dotenv()

app = FastAPI()

# Include the video conversion router
app.include_router(resume_extract_router,prefix="/api/v1/extract-resume", tags=["Resume Parser"])

app.include_router(video_router, prefix="/api/v1/video_process", tags=["video-process"])

# Question Generator router
app.include_router(q_generator_router, prefix="/api/v1/q_generator", tags=["question-generator"])

# Overall generator router
app.include_router(overall_generator_router, prefix="/api/v1/overall_generator", tags=["overall-generator"])

@app.get("/")
def read_root():
    return {"message": f"Welcome to the {config.PROJECT_NAME} API", "version": config.VERSION}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=False)
    

