# app/services/convert.py

from moviepy import VideoFileClip
import speech_recognition as sr
from pydub import AudioSegment
import librosa
import os

def convert_video_to_audio(video_path: str, audio_path: str):
    try:
        # Load the video file
        video_clip = VideoFileClip(video_path)

        # Extract audio from the video
        audio = video_clip.audio

        if audio is None:
            video_clip.close()
            raise Exception("Video file has no audio track.")

        # Write the audio to the specified output file (e.g., MP3)
        audio.write_audiofile(audio_path)

        # Close the video and audio clips to release resources
        video_clip.close()
        audio.close()

        return audio_path

    except Exception as e:
        raise Exception(f"Error during conversion: {str(e)}")


# convert audio to text function
def extract_text_from_audio(audio_path: str):
    import logging
    recognizer = sr.Recognizer()
    
    try:
        # Convert MP3 to WAV format using pydub and ensure it is PCM, mono, 16-bit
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





