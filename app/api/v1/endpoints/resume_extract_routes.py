from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from io import BytesIO
import os
from typing import Dict, Any
from app.services.resumeExtract import extract_text_from_resume, parse_resume_with_openAI
import asyncio
resume_router = APIRouter()

@resume_router.post("/extract-resume", response_model=Dict[str, Any])
async def extract_resume(file: UploadFile = File(...)):
    """Endpoint to extract and parse resume information"""
    if file.content_type != "application/pdf":
        raise HTTPException( 
            status_code=400,
            detail="Only PDF files are supported"
        )

    try:
        # Read and validate file size (max 5MB)
        contents = await file.read()
        if len(contents) > 5 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="File too large (max 5MB)")

        # Extract text
        pdf_file = BytesIO(contents)
        resume_text = await asyncio.to_thread(extract_text_from_resume, pdf_file)


        # Parse with OpenRouter
        parsed_data = await parse_resume_with_openAI(resume_text)
        print(parsed_data)
        return JSONResponse(content=parsed_data)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Resume processing failed: {str(e)}"
        )