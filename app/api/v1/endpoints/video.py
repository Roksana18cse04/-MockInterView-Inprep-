from fastapi import APIRouter, File, UploadFile
from fastapi.responses import FileResponse
from app.services.VideoToExtractTextandAudio import convert_video_to_audio,extract_text_from_audio
from app.services.frameCreate import create_frames
import os
from app.core.config import config
import speech_recognition as sr


router = APIRouter()


@router.post("/VideoToExtractText/")
async def convert(file: UploadFile = File(...)):
    try:
        # Temporary paths based on config
        temp_video_path = os.path.join(config.TEMP_VIDEO_PATH, file.filename)
        temp_audio_filename = f"{file.filename.rsplit('.', 1)[0]}.mp3"
        temp_audio_path = os.path.join(config.TEMP_AUDIO_PATH, temp_audio_filename)
        
        # Ensure the temp directories exist
        os.makedirs(config.TEMP_VIDEO_PATH, exist_ok=True)
        os.makedirs(config.TEMP_AUDIO_PATH, exist_ok=True)

        # Save the uploaded video file to the temporary location
        with open(temp_video_path, "wb") as f:
            f.write(await file.read())

        # Check if the uploaded file is a valid video
        if not temp_video_path.lower().endswith(('.mp4', '.mov', '.avi', '.mkv')):
            raise ValueError("The uploaded file is not a valid video file.")

        # Convert the video to audio
        audio_file_path = convert_video_to_audio(temp_video_path, temp_audio_path)

        # Extract text from the audio
        extracted_text = extract_text_from_audio(audio_file_path)

        # Analyze the extracted text for tone, accuracy, and improvement suggestions
        #analysis_result = analyze_text(extracted_text)
        
        #Frame Create from the Vedio
        
         # Define the folder where frames will be saved
        frame_folder_path = os.path.join(config.FRAMES_FOLDER, file.filename.rsplit('.', 1)[0])

        # Create frames from the video
        create_frames(temp_video_path, frame_folder_path, frame_rate=1)


        # Clean up the temporary video file after conversion
        os.remove(temp_video_path)

        # Return the transcribed text, analysis result, and audio file name for download
        return {
            "audio_filename": temp_audio_filename,
            "transcribed_text": extracted_text,
            #"analysis": analysis_result
        }
    
    except Exception as e:
        return {"error": str(e)}
        
    

@router.get("/download-audio/{audio_filename}")
async def download_audio(audio_filename: str):
    try:
        audio_path = os.path.join(config.TEMP_AUDIO_PATH, audio_filename)
        if not os.path.exists(audio_path):
            return {"error": "Audio file not found."}
        return FileResponse(audio_path, media_type="audio/mpeg", filename=audio_filename)
    except Exception as e:
        return {"error": str(e)}
