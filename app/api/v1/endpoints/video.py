'''from fastapi import APIRouter, File, UploadFile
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
'''


# app/api/routes/video_analysis.py
from fastapi import APIRouter, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
import os
import shutil
import pandas as pd
from app.core.config import config
from app.services.bodylanguage import BodyAnalysisService
from app.services.VideoToExtractTextandAudio import convert_video_to_audio, extract_text_from_audio
from app.services.frameCreate import create_frames

router = APIRouter(prefix="/api/video-analysis", tags=["Video Analysis"])

# Initialize services
body_analysis_service = BodyAnalysisService(config.BODY_ANALYSIS_FOLDER)

@router.post("/analyze/")
async def analyze_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    save_frames: bool = False,
    analyze_body: bool = True,
    extract_audio: bool = True
):
    """
    Comprehensive video analysis endpoint that can:
    - Analyze body language
    - Extract and transcribe audio
    - Create frames from the video
    """
    try:
        # Ensure upload directory exists
        os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(config.TEMP_AUDIO_PATH, exist_ok=True)
        
        # Check file extension
        if not file.filename.lower().endswith(tuple(config.ALLOWED_EXTENSIONS)):
            raise HTTPException(
                status_code=400, 
                detail=f"Only {', '.join(config.ALLOWED_EXTENSIONS)} files are allowed"
            )
        
        # Create a unique filename
        file_extension = file.filename.split('.')[-1]
        temp_video_path = os.path.join(config.UPLOAD_FOLDER, f"temp_video_{file.filename}")
        
        # Save uploaded file
        with open(temp_video_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        result = {}
        
        # Process body analysis if requested
        if analyze_body:
            # Create frames directory if needed for body analysis
            frames_output_folder = None
            if save_frames:
                video_name = os.path.splitext(file.filename)[0]
                frames_output_folder = os.path.join(config.FRAMES_FOLDER, video_name)
                os.makedirs(frames_output_folder, exist_ok=True)
            
            # Process video for body analysis
            csv_path, summary = body_analysis_service.process_video(
                temp_video_path, 
                save_frames, 
                frames_output_folder
            )
            
            # Get CSV filename from path
            csv_filename = os.path.basename(csv_path)
            
            # Add body analysis results to response
            result["body_analysis"] = {
                "csv_filename": csv_filename,
                "summary": summary,
                "download_url": f"/api/video-analysis/download-csv/{csv_filename}"
            }
        
        # Process audio extraction if requested
        if extract_audio:
            # Create temp audio path
            temp_audio_filename = f"{file.filename.rsplit('.', 1)[0]}.mp3"
            temp_audio_path = os.path.join(config.TEMP_AUDIO_PATH, temp_audio_filename)
            
            # Convert the video to audio
            audio_file_path = convert_video_to_audio(temp_video_path, temp_audio_path)
            
            # Extract text from the audio
            extracted_text = extract_text_from_audio(audio_file_path)
            
            # Add audio extraction results to response
            result["audio_extraction"] = {
                "audio_filename": temp_audio_filename,
                "transcribed_text": extracted_text,
                "download_url": f"/api/video-analysis/download-audio/{temp_audio_filename}"
            }
        
        # Always create frames from the video if save_frames is True
        if save_frames:
            frame_folder_path = os.path.join(config.FRAMES_FOLDER, file.filename.rsplit('.', 1)[0])
            os.makedirs(frame_folder_path, exist_ok=True)
            frames_created = create_frames(temp_video_path, frame_folder_path, frame_rate=1)
            result["frames"] = {
                "folder_path": frame_folder_path,
                "frames_created": frames_created
            }
        
        # Clean up temp video in background
        background_tasks.add_task(os.remove, temp_video_path)
        
        result["message"] = "Video analysis completed successfully"
        return result
        
    except Exception as e:
        # Clean up any temporary files if there was an error
        if 'temp_video_path' in locals() and os.path.exists(temp_video_path):
            os.remove(temp_video_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/download-csv/{csv_filename}")
async def download_csv(csv_filename: str):
    """
    Download body analysis results CSV file
    """
    csv_path = os.path.join(config.BODY_ANALYSIS_FOLDER, csv_filename)
    
    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Analysis file not found")
    
    return FileResponse(
        csv_path, 
        media_type="text/csv", 
        filename=csv_filename
    )

@router.get("/download-audio/{audio_filename}")
async def download_audio(audio_filename: str):
    """
    Download extracted audio file
    """
    audio_path = os.path.join(config.TEMP_AUDIO_PATH, audio_filename)
    
    if not os.path.exists(audio_path):
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    return FileResponse(
        audio_path, 
        media_type="audio/mpeg", 
        filename=audio_filename
    )

@router.get("/list-analyses")
async def list_analyses():
    """
    List all available body analyses
    """
    try:
        analyses = []
        
        # Ensure directory exists
        if not os.path.exists(config.BODY_ANALYSIS_FOLDER):
            return {"analyses": []}
        
        # List all CSV files
        for filename in os.listdir(config.BODY_ANALYSIS_FOLDER):
            if filename.endswith('.csv'):
                file_path = os.path.join(config.BODY_ANALYSIS_FOLDER, filename)
                
                # Get file creation time
                created_at = os.path.getctime(file_path)
                
                # Get summary statistics from CSV
                try:
                    df = pd.read_csv(file_path)
                    stats = {
                        "frames_analyzed": len(df),
                        "eye_contact_percentage": round(df["eye_contact"].mean() * 100, 2) if not df.empty else 0,
                        "most_common_posture": df["posture"].value_counts().index[0] if not df.empty else "Unknown"
                    }
                except Exception:
                    stats = {"error": "Could not read file statistics"}
                
                analyses.append({
                    "filename": filename,
                    "created_at": created_at,
                    "download_url": f"/api/video-analysis/download-csv/{filename}",
                    "stats": stats
                })
        
        return {"analyses": sorted(analyses, key=lambda x: x["created_at"], reverse=True)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))