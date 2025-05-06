import logging
import os
import requests
import librosa
import uuid
from dotenv import load_dotenv
# from pydub import AudioSegment
# import speech_recognition as sr

load_dotenv(override=True) 


# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_audio_metrics(audio_file_path: str) -> dict:
    """Analyze audio file and extract key metrics."""
    try:
        y, sr = librosa.load(audio_file_path)

        # Pitch estimation
        pitch, mag = librosa.core.piptrack(y=y, sr=sr)
        pitch_mean = pitch.mean() if pitch.size > 0 else 0
        
        # Convert assessments to numeric scores (0-10 scale)
        tone_str = "confident" if pitch_mean > 200 else "neutral"
        tone_score = 8 if tone_str == "confident" else 5
        
        # Pacing (speed of speech)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        pacing_str = "fast" if tempo > 120 else "slow"
        pacing_score = 7 if pacing_str == "fast" else 4
        
        # Clarity
        rms_mean = librosa.feature.rms(y=y).mean()
        clarity_str = "clear" if rms_mean > 0.02 else "unclear"
        clarity_score = 9 if clarity_str == "clear" else 3
        
        # Volume
        volume_str = "appropriate" if rms_mean > 0.05 else "too soft"
        volume_score = 8 if volume_str == "appropriate" else 4
        
        # Calculate total score (average of all metric scores)
        total_score = (tone_score + pacing_score + clarity_score + volume_score) / 4.0
        
        return {
            "tone": tone_str,
            "pacing": pacing_str,
            "clarity": clarity_str,
            "volume": volume_str,
            "total_score": round(total_score, 2)  # Round to 2 decimal places
        }
    
    except Exception as e:
        logger.error(f"Audio analysis failed: {str(e)}")
        return {
            "tone": "neutral",
            "pacing": "medium",
            "clarity": "unclear", 
            "volume": "unknown",
            "total_score": 0.0
        }

def generate_articulation_feedback(text: str, audio_metrics: dict) -> str:
    """Generate feedback on speaker's articulation based on text and audio metrics.
    
    Args:
        text (str): Transcript of the speech
        audio_metrics (dict): Dictionary containing audio analysis metrics
            
    Returns:
        str: Generated feedback text
    """
    try:
        # OpenRouter API URL and your API Key
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")  # Set your OpenRouter API key as an environment variable


        total_score = audio_metrics["total_score"] 
        # Create the prompt for the feedback generation
        prompt = f"""
         You are an AI interviewer providing feedback on Articulation  observed during the interview focusing on:
        - Text Transcript: "{text}"
            - Audio Analysis Metrics:
                - Tone: {audio_metrics['tone']} (e.g., confident, neutral, nervous)
                - Pacing: {audio_metrics['pacing']} (e.g., fast, slow, appropriate)
                - Clarity: {audio_metrics['clarity']} (e.g., clear, unclear, mumbled)
                - Volume: {audio_metrics['volume']} (e.g., too soft, too loud, appropriate)
            * Use friendly, supportive language and speak directly to the candidate using 'you'."
            Avoid any generic framing like 'here is the  'articulation feedback 'or 'feedback '."Be no more than 2–3 short sentences (max 45–50 words)
            Please write a short paragraph of feedback evaluating the user's Ariculation Spoken Tone Analysis. Focus on  Tone,Pacing,Clarity,Volume. 
            Do not mention any numeric score in the feedback.
            The feedback should be short, unique, and beautifully representative with a motivational tone only 3 or 4 sentence only one paragraph.

            """
        
        # Step 2: OpenRouter API call
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {openrouter_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "ai-mock-interview",  # Optional but recommended for OpenRouter analytics
        }
        payload = {
            "model": "meta-llama/llama-3.1-8b-instruct",  # or "anthropic/claude-3-opus-20240229"
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        # Send the request to OpenRouter API
        response = requests.post(url, headers=headers, json=payload,timeout=10)
        response.raise_for_status()
        response_json = response.json()

        if "choices" in response_json and len(response_json["choices"]) > 0:
            result = response_json["choices"][0]["message"]["content"]
            print(result)
        else:
            logger.error(f"Unexpected API response format: {response_json}")
            result = "Behavioral feedback could not be generated due to unexpected API response."

        return {
            "feedback": result,
            "score": total_score*10,
        }
    except Exception as e:
        # Log the error and return a fallback message
        logger.error(f"Feedback generation failed: {str(e)}")
        return "Behavioral feedback could not be generated at this time."
