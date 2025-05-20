from moviepy import VideoFileClip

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

        print(f"Audio has been successfully extracted and saved to {audio_path}")

    except Exception as e:
        print(f"Error during conversion: {str(e)}")


# Example usage
if __name__ == "__main__":
    video_file = "C:/Users/Roksana Akter/Desktop/AI/data/video/IELTS Speaking Test Band 7.0 Mock Test   Uzbek Student.mp4"  # Replace with your video file path
    audio_file = "output_audio.mp3"  # Replace with the desired output audio file path
    
    convert_video_to_audio(video_file, audio_file)
