from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
import os
import uuid
from app.services.feedbackGenerateBody import BodyAnalysisService
from app.services.VideoToExtractTextandAudio import convert_video_to_audio,extract_text_from_audio
from app.services.FeedbackGenerateArticulation import generate_articulation_feedback,analyze_audio_metrics
from app.services.Problem_Solving_FeedbackGenarate import problem_solving_Feedback
from app.services.frameCreate import create_frames
from app.core.config import config
from app.models.request import InputData


router = APIRouter()

@router.post("/process-video/")
async def process_video(Question:str,file: UploadFile = File(...)):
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
        if not temp_video_path.lower().endswith(('.mp4', '.mov', '.avi', '.mkv', '.wmv')):
            raise ValueError("The uploaded file is not a valid video file.")

        # Convert the video to audio
        audio_file_path = convert_video_to_audio(temp_video_path, temp_audio_path)

        # Extract text from the audio
        extracted_text = extract_text_from_audio(audio_file_path)
        audio_metrics = analyze_audio_metrics(audio_file_path)

        # Generate articulation feedback
        feedback = generate_articulation_feedback(extracted_text, audio_metrics)

        # Define the folder where frames will be saved
        frame_folder_path = os.path.join(config.FRAMES_FOLDER, file.filename.rsplit('.', 1)[0])

        # Create frames from the video
        create_frames(temp_video_path, frame_folder_path, frame_rate=1)

        # Initialize body language analysis
        analysis_output_folder = os.path.join(config.BODY_ANALYSIS_FOLDER, str(uuid.uuid4()))
        annotated_frames_folder = os.path.join(config.BODY_ANALYSIS_FOLDER, str(uuid.uuid4()))

        os.makedirs(analysis_output_folder, exist_ok=True)
        os.makedirs(annotated_frames_folder, exist_ok=True)
       

        # Initialize and run analysis
        analyzer = BodyAnalysisService(analysis_output_folder)
        csv_path, summary, body_feedback = analyzer.process_video(
            temp_video_path,
            save_frames=True,
            frames_output_folder=annotated_frames_folder
        )
        input_data = InputData(question=Question, transcript=extracted_text)
        solving_feedback = problem_solving_Feedback(input_data)
        # Clean up the temporary video file after conversion
        os.remove(temp_video_path)

        # Return the transcribed text, analysis result, and audio file name for download
        if "rate limit" in body_feedback.get("feedback", "").lower() or "could not be generated" in body_feedback.get("feedback", "").lower():
            raise HTTPException(status_code=429, detail="Rate limit exceeded for feedback generation API. Please try again later.")
        
        return {
            "audio_filename": temp_audio_filename,
            "transcribed_text": extracted_text,
            "articulation_feedback": feedback,  # Include articulation feedback here
            "analysis_csv": csv_path,
            "summary": summary,
            "body_feedback": body_feedback["feedback"],
            "bodyScore": body_feedback["total_score"],
            "problem_solving_feedback": solving_feedback["feedback"],
            "problemsolving_Accuracy":solving_feedback["accuracy_percentage"],
            "annotated_frames_folder": annotated_frames_folder
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")
