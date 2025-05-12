from fastapi import APIRouter
from pydantic import BaseModel
from app.models.request import Assessment
from typing import List
from app.services.overallGenerator import make_feedbacks_and_scores
import requests
import os
from dotenv import load_dotenv

router = APIRouter()
load_dotenv(override=True)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

@router.post("/overall-generator")
def overall_generator(data: List[Assessment]):
    res=make_feedbacks_and_scores(data)
    print(res)
    # Step 1: Build prompt

    return res
