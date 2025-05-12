from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any

from app.models.request import ResumeData

from app.services.aboutme import generate_about_me

router = APIRouter()

@router.post("/about-me")
async def generate_about_me_endpoint(data: dict = Body(...)):
    """
    Endpoint to generate an 'About Me' section for a resume.
    """
    a=generate_about_me(data)
    return a
    