# app/main.py

from fastapi import FastAPI
from app.api.v1.endpoints.video import router as video_router
from app.core.config import config  # Import configuration settings
import os

app = FastAPI()

# Include the video conversion router
app.include_router(video_router, prefix="/api/v1/video", tags=["video"])
app.include_router(video_router, prefix="/api/v1/video", tags=["video"])
@app.get("/")
def read_root():
    return {"message": f"Welcome to the {config.PROJECT_NAME} API", "version": config.VERSION}
