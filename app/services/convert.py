# app/services/convert.py

from moviepy import VideoFileClip
import os

def convert_video_to_audio(video_path: str, audio_path: str):
    try:
        # Load the video file
        video_clip = VideoFileClip(video_path)

        # Extract audio from the video
        audio = video_clip.audio

        # Write the audio to the specified output file (e.g., MP3)
        audio.write_audiofile(audio_path)

        # Close the video and audio clips to release resources
        video_clip.close()
        audio.close()

        return audio_path

    except Exception as e:
        raise Exception(f"Error during conversion: {str(e)}")
