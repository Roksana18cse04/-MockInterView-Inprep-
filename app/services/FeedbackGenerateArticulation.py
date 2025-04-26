import logging
import os
import requests
import librosa
import uuid
# from pydub import AudioSegment
# import speech_recognition as sr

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

# def extract_text_from_audio(audio_path: str) -> str:
#     """Extract text from audio using speech recognition.
    
#     Args:
#         audio_path (str): Path to the audio file
        
#     Returns:
#         str: Recognized text from the audio
#     """
#     recognizer = sr.Recognizer()
    
#     try:
#         # Convert MP3 to WAV format using pydub
#         wav_audio_path = audio_path.replace('.mp3', '.wav')
#         audio = AudioSegment.from_mp3(audio_path)
#         audio.export(wav_audio_path, format='wav')

#         # Log audio file info
#         logging.info(f"Audio converted to WAV at {wav_audio_path}, duration: {len(audio)} ms")

#         # Load the WAV file into speech recognition
#         with sr.AudioFile(wav_audio_path) as source:
#             audio_data = recognizer.record(source)
        
#         # Perform speech recognition to extract text
#         try:
#             text = recognizer.recognize_google(audio_data, language="eng")
#         except sr.RequestError as e:
#             raise Exception(f"Google Speech Recognition API request failed: {str(e)}")
#         except sr.UnknownValueError:
#             raise Exception("Google Speech Recognition could not understand audio")

#         # Clean up the temporary WAV file after processing
#         os.remove(wav_audio_path)

#         return text
    
#     except Exception as e:
#         raise Exception(f"Error during speech recognition: {str(e)}")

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
        You are an AI designed to analyze the tone and vocal clarity of a speaker’s audio. Your task is to assess the following aspects:
        - Text Transcript: "{text}"
            - Audio Analysis Metrics:
                - Tone: {audio_metrics['tone']} (e.g., confident, neutral, nervous)
                - Pacing: {audio_metrics['pacing']} (e.g., fast, slow, appropriate)
                - Clarity: {audio_metrics['clarity']} (e.g., clear, unclear, mumbled)
                - Volume: {audio_metrics['volume']} (e.g., too soft, too loud, appropriate)
            Tone:
            Determine whether the speaker's tone is neutral, confident, enthusiastic, or any other relevant descriptor.
            Assess if the tone changes throughout the speech (i.e., is it monotone, dynamic, etc.?).
            Vocal Clarity:
            Evaluate the clarity of the speaker's articulation. Is the speech easy to understand, or are there any issues with pronunciation, speed, or background noise?
            Feedback Generation:
            Provide positive feedback on the strengths of the speaker’s tone and vocal clarity.
            Identify any drawbacks in the tone and suggest areas for improvement (e.g., pacing, pitch variation, pauses).
            Scoring:
            Based on the tone and clarity, assign a score for vocal effectiveness on a scale of 1 to 100, where 100 is the best and 1 is the worst.

            Make sure to focus on actionable feedback that can help the speaker improve their delivery.
            Make the feedback concise, professional, and constructive, under 3 sentences.
            """
        
        # Step 2: OpenRouter API call
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {openrouter_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "your-app-name-or-domain",  # Optional but recommended for OpenRouter analytics
        }
        payload = {
            "model": "meta-llama/llama-3.3-70b-instruct",  # or "anthropic/claude-3-opus-20240229"
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        # Make the API call
        url = "https://openrouter.ai/api/v1/chat/completions"
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        response_json = response.json()

        if "choices" in response_json and len(response_json["choices"]) > 0:
            result = response_json["choices"][0]["message"]["content"]
            print(result)
        else:
            logger.error(f"Unexpected API response format: {response_json}")
            result = "Behavioral feedback could not be generated due to unexpected API response."

        return {
            "total_Score": total_score,
            "feedback": result
        }
    except Exception as e:
        # Log the error and return a fallback message
        logger.error(f"Feedback generation failed: {str(e)}")
        return "Behavioral feedback could not be generated at this time."
