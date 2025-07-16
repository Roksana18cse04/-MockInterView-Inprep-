from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
from fastapi.responses import FileResponse
import os
import uuid
from app.services.feedbackGenerateBody import BodyAnalysisService
from app.services.VideoToAudio import convert_video_to_audio
from app.services.FeedbackGenerateArticulation import generate_articulation_feedback,analyze_audio_metrics
from app.services.convertAudioToText import transcribe_audio_to_text
from app.services.Problem_Solving_FeedbackGenarate import problem_solving_feedback
from app.services.suggessionScore import calculate_mock_interview_score, generate_overall_feedback
from app.core.config import config
from app.models.request import InputData, FeedbackScore, FeedbackData
import cloudinary
import cloudinary.uploader
import shutil
import traceback
import time
from pathlib import Path
router = APIRouter()

import requests


@router.post("/process-video/")
async def process_video(
    qid: str = Form(...),
    interview_id: str = Form(...),
    questionBank_id: str = Form(...),
    user_id: str = Form(...),
    isSummary: bool = Form(...),
    islast: bool = Form(...),
    question: str = Form(...),
    expected_answer: str | None = Form(None),
    file: UploadFile = File(...)
):
    try:
        start_time = time.time()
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
        if not temp_video_path.lower().endswith(('.mp4', '.mov', '.avi', '.mkv', '.wmv ')):
            raise ValueError("The uploaded file is not a valid video file.")

        # Convert the video to audio
        audio_file_path = convert_video_to_audio(temp_video_path, temp_audio_path)

        # Extract text from the audio
        #extracted_text = extract_text_from_audio(audio_file_path) #roksana
        extracted_text = transcribe_audio_to_text(audio_file_path) # marzia
        
        audio_metrics = analyze_audio_metrics(audio_file_path)

        # Generate articulation feedback
        feedback = generate_articulation_feedback(extracted_text, audio_metrics)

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

        # Clean up the temporary video file after conversion

        # problem solving feedback
        if not expected_answer or expected_answer.strip().lower() == "string" or expected_answer.strip() == "":
            expected_answer = None

        input=InputData(
            question=question,
            transcript=extracted_text,
            expected_answer=expected_answer
        )
        print("input---------------",extracted_text)
        ps_feedback = problem_solving_feedback(input)
        print("ps_feedback_response:----------", ps_feedback)

        # if ps_feedback["score"] == "Not available":
        #     ps_feedback["score"] = 0  # or None or any default you want
        # else:
        #     ps_feedback["score"] = int(ps_feedback["score"])
        if isinstance(ps_feedback["score"], dict):
            ps_score = round(
                (ps_feedback["score"].get("content_accuracy", 0) * 0.5)
                + (ps_feedback["score"].get("problem_solving_accuracy", 0) * 0.5)
            )
        else:
            ps_score = 0  # fallback if not properly formatted


        # calculate feedback score
        # feedback_score = FeedbackScore(
        #     articulation_score=round(feedback["score"]),
        #     behavioral_score=round(body_feedback["score"]),   
        #     problem_solving_score=ps_feedback["score"]
        # )
        feedback_score = FeedbackScore(
            articulation_score=round(feedback["score"]),
            behavioral_score=round(body_feedback["score"]),
            problem_solving_score=ps_score
        )

        feedback_data = FeedbackData(
            articulation_feedback=feedback["feedback"],
            behavioral_feedback=body_feedback["feedback"],
            problem_solving_feedback=ps_feedback["feedback"]
        )
        score=calculate_mock_interview_score(feedback_score)
        overall_feedback = generate_overall_feedback(feedback_data)

        # --- Upload to Cloudinary ---
        response = cloudinary.uploader.upload_large(
            temp_video_path,
            resource_type="video"
        )

        video_url = response['secure_url']

        if Path(config.DATA_DIR).exists():
            shutil.rmtree(config.DATA_DIR)
        
        end_time = time.time()
        print("🧠 GPT-4-turbo Feedback generation time:", end_time - start_time, "seconds")    

        # Return the transcribed text, analysis result, and audio file name for download
        return {
            "qid": qid,
            "interview_id": interview_id,
            "questionBank_id": questionBank_id,
            "user_id": user_id,
            "isSummary": isSummary,
            "islast": islast,
            "video_url": video_url,
            "assessment":{
                "Articulation": feedback,
                "Behavioural_Cue": body_feedback,
                "Problem_Solving": {
                    "feedback": ps_feedback["feedback"],
                    "score": ps_score
                },
                "Inprep_Score": score,
                "what_can_i_do_better": overall_feedback,              
                "Content_Score": ps_feedback["score"].get("content_accuracy", 0)
            }       
        }
    except Exception as e:
        traceback.print_exc()  # 🔥 This will print full error in your terminal
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")
