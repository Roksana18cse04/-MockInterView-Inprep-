'''import cv2
import mediapipe as mp
import pandas as pd

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Eye contact detection function
def check_eye_contact(landmarks, frame_width):
    """Detects if person is making eye contact with camera"""
    nose = landmarks[mp_pose.PoseLandmark.NOSE]
    left_eye = landmarks[mp_pose.PoseLandmark.LEFT_EYE]
    
    # Calculate horizontal deviation from center
    eye_center_x = (nose.x + left_eye.x) / 2
    deviation = abs(eye_center_x - 0.5) * frame_width  # 0.5 = screen center
    
    return deviation < 30  # True if looking at camera (30px threshold)

# Posture analysis function
def analyze_posture(landmarks, frame_width, frame_height):
    """Analyzes body posture and returns classification"""
    # Get key points
    left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
    right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
    left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
    right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
    left_wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST]
    right_wrist = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]

    # Calculate alignment metrics
    shoulder_slope = abs((left_shoulder.y - right_shoulder.y) / 
                     (left_shoulder.x - right_shoulder.x + 1e-6))
    hip_slope = abs((left_hip.y - right_hip.y) / 
                (left_hip.x - right_hip.x + 1e-6))

    # Classify posture
    if shoulder_slope < 0.1 and hip_slope < 0.1:
        posture = "Good Posture"
        confidence = 0.9
    elif shoulder_slope > 0.2 or hip_slope > 0.2:
        posture = "Slouching"
        confidence = 0.6
    else:
        posture = "Neutral"
        confidence = 0.7

    # Check for crossed arms
    if (left_wrist.x > right_shoulder.x) or (right_wrist.x < left_shoulder.x):
        posture += " (Arms Crossed)"
        confidence *= 0.8

    return posture, confidence

# Process video
video_path = "C:/Users/Roksana Akter/Desktop/MockInterview/data/video/Speak English with me   5 min Speaking Practice   Improve Your Speaking Skills.mp4"
cap = cv2.VideoCapture(video_path)
posture_data = []

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Process frame
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb_frame)

    if results.pose_landmarks:
        h, w = frame.shape[:2]
        
        # Analyze features
        eye_contact = check_eye_contact(results.pose_landmarks.landmark, w)
        posture, confidence = analyze_posture(results.pose_landmarks.landmark, w, h)
        
        # Store results
        posture_data.append({
            "frame": int(cap.get(cv2.CAP_PROP_POS_FRAMES)),
            "eye_contact": eye_contact,
            "posture": posture,
            "confidence": round(confidence, 2)
        })

        # Visualize (optional)
        mp.solutions.drawing_utils.draw_landmarks(
            frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        
        cv2.putText(frame, f"Posture: {posture}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Eye Contact: {'Yes' if eye_contact else 'No'}", (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        cv2.imshow('Analysis', frame)
        if cv2.waitKey(1) == ord('q'):
            break

# Save results
df = pd.DataFrame(posture_data)
df.to_csv("posture_analysis_report.csv", index=False)

cap.release()
cv2.destroyAllWindows()'''


# app/services/body_analysis.py
import cv2
import mediapipe as mp
import pandas as pd
import os
import uuid
from datetime import datetime

class BodyAnalysisService:
    def __init__(self, output_folder):
        self.output_folder = output_folder
        os.makedirs(output_folder, exist_ok=True)
        
        # Initialize MediaPipe Pose
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    
    def check_eye_contact(self, landmarks, frame_width):
        """Detects if person is making eye contact with camera"""
        nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
        left_eye = landmarks[self.mp_pose.PoseLandmark.LEFT_EYE]
        
        # Calculate horizontal deviation from center
        eye_center_x = (nose.x + left_eye.x) / 2
        deviation = abs(eye_center_x - 0.5) * frame_width  # 0.5 = screen center
        
        return deviation < 30  # True if looking at camera (30px threshold)

    def analyze_posture(self, landmarks, frame_width, frame_height):
        """Analyzes body posture and returns classification"""
        # Get key points
        left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
        left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
        left_wrist = landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
        right_wrist = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]

        # Calculate alignment metrics
        shoulder_slope = abs((left_shoulder.y - right_shoulder.y) / 
                        (left_shoulder.x - right_shoulder.x + 1e-6))
        hip_slope = abs((left_hip.y - right_hip.y) / 
                    (left_hip.x - right_hip.x + 1e-6))

        # Classify posture
        if shoulder_slope < 0.1 and hip_slope < 0.1:
            posture = "Good Posture"
            confidence = 0.9
        elif shoulder_slope > 0.2 or hip_slope > 0.2:
            posture = "Slouching"
            confidence = 0.6
        else:
            posture = "Neutral"
            confidence = 0.7

        # Check for crossed arms
        if (left_wrist.x > right_shoulder.x) or (right_wrist.x < left_shoulder.x):
            posture += " (Arms Crossed)"
            confidence *= 0.8

        return posture, confidence
    
    def process_video(self, video_path, save_frames=False, frames_output_folder=None):
        """
        Process video for body language analysis
        
        Args:
            video_path: Path to the video file
            save_frames: Whether to save annotated frames
            frames_output_folder: Where to save frames if save_frames is True
            
        Returns:
            Path to the saved CSV file with analysis results
        """
        cap = cv2.VideoCapture(video_path)
        posture_data = []
        frame_count = 0
        
        if save_frames and frames_output_folder:
            os.makedirs(frames_output_folder, exist_ok=True)
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            frame_count += 1
            
            # Process every 5th frame for efficiency
            if frame_count % 5 != 0:
                continue

            # Process frame
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.pose.process(rgb_frame)

            if results.pose_landmarks:
                h, w = frame.shape[:2]
                
                # Analyze features
                eye_contact = self.check_eye_contact(results.pose_landmarks.landmark, w)
                posture, confidence = self.analyze_posture(results.pose_landmarks.landmark, w, h)
                
                # Store results
                timestamp = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0  # Convert to seconds
                posture_data.append({
                    "frame": int(cap.get(cv2.CAP_PROP_POS_FRAMES)),
                    "timestamp": round(timestamp, 2),
                    "eye_contact": eye_contact,
                    "posture": posture,
                    "confidence": round(confidence, 2)
                })

                # Save annotated frame if requested
                if save_frames and frames_output_folder:
                    # Draw landmarks
                    mp.solutions.drawing_utils.draw_landmarks(
                        frame, results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)
                    
                    # Add text annotations
                    cv2.putText(frame, f"Posture: {posture}", (20, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.putText(frame, f"Eye Contact: {'Yes' if eye_contact else 'No'}", (20, 70),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    # Save frame
                    frame_path = os.path.join(frames_output_folder, f"frame_{frame_count}.jpg")
                    cv2.imwrite(frame_path, frame)

        # Generate a unique filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"posture_analysis_{timestamp}_{uuid.uuid4().hex[:8]}.csv"
        output_path = os.path.join(self.output_folder, filename)
        
        # Save results to CSV
        df = pd.DataFrame(posture_data)
        df.to_csv(output_path, index=False)
        
        # Generate summary statistics
        summary = {
            "total_frames_analyzed": len(posture_data),
            "eye_contact_percentage": round(df["eye_contact"].mean() * 100, 2),
            "posture_breakdown": df["posture"].value_counts().to_dict(),
            "average_confidence": round(df["confidence"].mean(), 2)
        }
        
        cap.release()
        
        return output_path, summary