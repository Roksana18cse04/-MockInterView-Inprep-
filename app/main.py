# app/main.py
from fastapi import FastAPI
from app.core.config import config  # Import configuration settings
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from app.api.v1.endpoints.resume_extract_routes import resume_router as resume_extract_router
from app.api.v1.endpoints.video_process import router as video_router
from app.api.v1.endpoints.q_generator import router as q_generator_router
from app.api.v1.endpoints.overall_generator import router as overall_generator_router
from app.api.v1.endpoints.aboutmeRoutes import router as aboutme_router

import utils.transport
import utils.session
app = FastAPI(
    root_path="/in-prep",
)

# # 👇 List the frontend origins you want to allow
# origins = [
#     "http://localhost:5173",  # Vite default
#     "http://127.0.0.1:5173",  # Also safe to add this
# ]
# # If you actually need to force HTTPS
# app.add_middleware(HTTPSRedirectMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173","https://cerulean-pavlova-50e690.netlify.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include the video conversion router
app.include_router(resume_extract_router,prefix="/api/v1/extract-resume", tags=["Resume Parser"])
# Include the About Me router
app.include_router(aboutme_router, prefix="/api/v1/about_me", tags=["About Me"])

app.include_router(video_router, prefix="/api/v1/video_process", tags=["video-process"])

# Question Generator router
app.include_router(q_generator_router, prefix="/api/v1/q_generator", tags=["question-generator"])

# Overall generator router
app.include_router(overall_generator_router, prefix="/api/v1/overall_generator", tags=["overall-generator"])

@app.get("/")
def read_root():
    return {"message": f"Welcome to the {config.PROJECT_NAME} API", "version": config.VERSION}
