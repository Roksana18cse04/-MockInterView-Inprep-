from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any
from app.services.aboutme import generate_about_me

router = APIRouter()

@router.post("/about-me")
async def generate_about_me_endpoint(data: dict = Body(...)):
    result = await generate_about_me(data)
    return result
