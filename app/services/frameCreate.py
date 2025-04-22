from moviepy import VideoFileClip
import cv2
import os

def create_frames(video_path, output_folder, frame_rate=1):
    """
    Extracts frames from a video at a specified frame rate and saves them as JPG images.

    Args:
        video_path (str): The path to the input video file.
        output_folder (str, optional): The folder where the extracted frames will be saved. Defaults to "frames".
        frame_rate (float, optional): The desired frame rate (frames per second) for extraction. Defaults to 1 frame per second.
    """
    try:
        # Load the video using MoviePy
        clip = VideoFileClip(video_path)

        # Create the output folder if it doesn't exist
        os.makedirs(output_folder, exist_ok=True)

        # Calculate the interval between frames based on the frame rate
        frame_interval = 1 / frame_rate

        # Iterate through the video frames at the specified interval
        for i, frame in enumerate(clip.iter_frames(fps=clip.fps * frame_interval)):
            # Convert the frame (which is a NumPy array from MoviePy) to an OpenCV image
            cv2.imwrite(os.path.join(output_folder, f"frame_{i+1:04d}.jpg"), cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))

        print(f"Successfully extracted frames to the '{output_folder}' folder.")

        # Close the video clip
        clip.close()

    except Exception as e:
        print(f"Error: Could not process video. {e}")

if __name__ == "__main__":
    video_file_path = input("Enter the path to your video file: ")
    output_directory = input("Enter the name of the output folder (default: frames): ") or "frames"
    try:
        fps = float(input("Enter the desired frame rate (frames per second, default: 1): ") or 1)
    except ValueError:
        print("Invalid frame rate. Using default value of 1 FPS.")
        fps = 1

    create_frames(video_file_path, output_directory, fps)
    #C:\Users\Roksana Akter\Desktop\MockInterview\data\images
    #C:\Users\Roksana Akter\Desktop\MockInterview\data\video\Speak English with me   5 min Speaking Practice   Improve Your Speaking Skills.mp4