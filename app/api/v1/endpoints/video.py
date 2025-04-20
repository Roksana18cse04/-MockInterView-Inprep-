# app/api/v1/endpoints/video.py

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import FileResponse
from app.services.convert import convert_video_to_audio
import os
from app.core.config import config

router = APIRouter()

@router.post("/convert/")
async def convert(file: UploadFile = File(...)):
    try:
        # Temporary paths based on config
        temp_video_path = os.path.join(config.TEMP_VIDEO_PATH, file.filename)
        temp_audio_path = os.path.join(config.TEMP_AUDIO_PATH, f"{file.filename.rsplit('.', 1)[0]}.mp3")
        
        # Ensure the temp directories exist
        os.makedirs(config.TEMP_VIDEO_PATH, exist_ok=True)
        os.makedirs(config.TEMP_AUDIO_PATH, exist_ok=True)

        # Save the uploaded video file to the temporary location
        with open(temp_video_path, "wb") as f:
            f.write(await file.read())

        # Convert the video to audio
        audio_file_path = convert_video_to_audio(temp_video_path, temp_audio_path)

        # Clean up the temporary video file after conversion
        os.remove(temp_video_path)

        # Return the audio file as a response to the client
        return FileResponse(audio_file_path, media_type="audio/mpeg", filename=os.path.basename(audio_file_path))
    
    except Exception as e:
        return {"error": str(e)}
