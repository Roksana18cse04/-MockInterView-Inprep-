import logging
import os
import requests
import librosa
import uuid
from pydub import AudioSegment
import speech_recognition as sr

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_audio_metrics(audio_file_path: str) -> dict:
    """Analyze audio file and extract key metrics.
    
    Args:
        audio_file_path (str): Path to the audio file
        
    Returns:
        dict: Dictionary containing audio metrics (tone, pacing, clarity, volume)
    """
    try:
        y, sr = librosa.load(audio_file_path)

        # Tone (pitch) estimation
        pitch, mag = librosa.core.piptrack(y=y, sr=sr)
        pitch_mean = pitch.mean() if pitch.size > 0 else 0
        tone = "confident" if pitch_mean > 200 else "neutral"

        # Pacing (speed of speech)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        pacing = "fast" if tempo > 120 else "slow"

        # Clarity (based on audio clarity and noise)
        rms_mean = librosa.feature.rms(y=y).mean()
        clarity = "clear" if rms_mean > 0.02 else "unclear"

        # Volume (loudness)
        volume = "appropriate" if rms_mean > 0.05 else "too soft"

        return {
            "tone": tone,
            "pacing": pacing,
            "clarity": clarity,
            "volume": volume
        }
    
    except Exception as e:
        logger.error(f"Audio analysis failed: {str(e)}")
        return {
            "tone": "neutral",
            "pacing": "medium",
            "clarity": "unclear",
            "volume": "unknown"
        }

def extract_text_from_audio(audio_path: str) -> str:
    """Extract text from audio using speech recognition.
    
    Args:
        audio_path (str): Path to the audio file
        
    Returns:
        str: Recognized text from the audio
    """
    recognizer = sr.Recognizer()
    
    try:
        # Convert MP3 to WAV format using pydub
        wav_audio_path = audio_path.replace('.mp3', '.wav')
        audio = AudioSegment.from_mp3(audio_path)
        audio.export(wav_audio_path, format='wav')

        # Log audio file info
        logging.info(f"Audio converted to WAV at {wav_audio_path}, duration: {len(audio)} ms")

        # Load the WAV file into speech recognition
        with sr.AudioFile(wav_audio_path) as source:
            audio_data = recognizer.record(source)
        
        # Perform speech recognition to extract text
        try:
            text = recognizer.recognize_google(audio_data, language="eng")
        except sr.RequestError as e:
            raise Exception(f"Google Speech Recognition API request failed: {str(e)}")
        except sr.UnknownValueError:
            raise Exception("Google Speech Recognition could not understand audio")

        # Clean up the temporary WAV file after processing
        os.remove(wav_audio_path)

        return text
    
    except Exception as e:
        raise Exception(f"Error during speech recognition: {str(e)}")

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
        openrouter_api_url = "https://api.openrouter.com/v1/chat/completions"
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")  # Set your OpenRouter API key as an environment variable
        
        # Create the prompt for the feedback generation
        prompt = f"""
            Analyze the interview video and its corresponding text:
            - Text Transcript: "{text}"
            - Audio Analysis Metrics:
                - Tone: {audio_metrics['tone']} (e.g., confident, neutral, nervous)
                - Pacing: {audio_metrics['pacing']} (e.g., fast, slow, appropriate)
                - Clarity: {audio_metrics['clarity']} (e.g., clear, unclear, mumbled)
                - Volume: {audio_metrics['volume']} (e.g., too soft, too loud, appropriate)

            Provide feedback on the articulation of the speaker, focusing on the following:
            1. Positive Observation: Highlight the strengths in tone and clarity.
            2. Area for Improvement: Suggest one area to improve, such as pacing or tone.
            3. Practical Tip: Offer one actionable tip for improvement.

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
            "model": "meta-llama/llama-4-maverick:free",  # or "anthropic/claude-3-opus-20240229"
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }

        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()["choices"][0]["message"]["content"]

        print(result)
        return {"feedback": result}

    except Exception as e:
        # Log the error and return a fallback message
        logger.error(f"Feedback generation failed: {str(e)}")
        return "Behavioral feedback could not be generated at this time."
