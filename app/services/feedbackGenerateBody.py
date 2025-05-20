import os
import logging
import cv2
import mediapipe as mp
import pandas as pd
import uuid
from datetime import datetime
from typing import List, Tuple, Dict, Optional
import requests
from dotenv import load_dotenv
import numpy as np
# Load environment variables from .env file
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # Set your OpenAI API key as an environment variable

# Set up logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Check and set HOME environment variable for Windows systems
if "HOME" not in os.environ and "USERPROFILE" in os.environ:
    os.environ["HOME"] = os.environ["USERPROFILE"]

class BodyAnalysisService:
    """Service for analyzing body language and posture in video interviews."""
    
    def __init__(self, output_folder: str):
        self.output_folder = output_folder
        os.makedirs(output_folder, exist_ok=True)
        
        # Initialize MediaPipe components
        self.mp_pose = mp.solutions.pose
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Configure detectors
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

    
    def check_eye_contact(self, 
                         pose_landmarks: List, 
                         face_landmarks: Optional[List], 
                         frame_width: int) -> bool:
        """
        Detect eye contact using both pose and face landmarks.
        
        Args:
            pose_landmarks: Detected pose landmarks
            face_landmarks: Detected face landmarks (optional)
            frame_width: Width of the video frame
            
        Returns:
            bool: True if eye contact is detected
        """
        try:
            # Use face mesh for precise eye detection if available
            if face_landmarks:
                left_iris = face_landmarks.landmark[468]  # Left iris center
                right_iris = face_landmarks.landmark[473]  # Right iris center
                iris_center_x = (left_iris.x + right_iris.x) / 2
                deviation = abs(iris_center_x - 0.5) * frame_width
                return deviation < 25  # Precise threshold in pixels
            
            # Fallback to pose-based detection
            nose = pose_landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_eye = pose_landmarks[self.mp_pose.PoseLandmark.LEFT_EYE]
            eye_center_x = (nose.x + left_eye.x) / 2
            deviation = abs(eye_center_x - 0.5) * frame_width
            return deviation < 30
        except Exception as e:
            logger.error(f"Error in eye contact detection: {e}")
            return False

    def analyze_posture(self, 
                       landmarks: List, 
                       frame_width: int, 
                       frame_height: int) -> Tuple[str, float]:
        """
        Analyze posture for interview scenarios.
        
        Args:
            landmarks: Detected pose landmarks
            frame_width: Width of the video frame
            frame_height: Height of the video frame
            
        Returns:
            tuple: (posture_description, confidence_score)
        """
        try:
            # Get key points
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
            left_wrist = landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
            right_wrist = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]

            # Calculate alignment metrics
            shoulder_slope = self._calculate_slope(left_shoulder, right_shoulder)
            hip_slope = self._calculate_slope(left_hip, right_hip)

            # Determine base posture
            posture, confidence = self._classify_base_posture(shoulder_slope, hip_slope)
            
            # Check for arm crossing or closed body language
            posture = self._check_arm_behavior(
                posture, 
                left_wrist, 
                right_wrist, 
                left_shoulder, 
                right_shoulder, 
                frame_width
            )
            
            return posture, confidence
        except Exception as e:
            logger.error(f"Error in posture analysis: {e}")
            return "Error in posture analysis", 0.0

    def _calculate_slope(self, point1, point2) -> float:
        """Calculate slope between two points."""
        return abs((point1.y - point2.y) / (point1.x - point2.x + 1e-6))
    
    def _classify_base_posture(self, shoulder_slope: float, hip_slope: float) -> Tuple[str, float]:
        """Classify posture based on shoulder and hip slopes."""
        if shoulder_slope < 0.08 and hip_slope < 0.08:
            return "Excellent Interview Posture", 0.95
        elif shoulder_slope > 0.25 or hip_slope > 0.25:
            return "Poor Posture (Needs Improvement)", 0.5
        return "Acceptable Posture", 0.75
    
    def _check_arm_behavior(self, 
                          posture: str, 
                          left_wrist, 
                          right_wrist, 
                          left_shoulder, 
                          right_shoulder, 
                          frame_width: int) -> str:
        """Check for arm crossing or closed body language."""
        wrist_distance = abs(left_wrist.x - right_wrist.x) * frame_width
        
        if wrist_distance < 0.15 * frame_width:  # Arms close together
            return f"{posture} (Closed Body Language)"
        elif (left_wrist.x > right_shoulder.x) or (right_wrist.x < left_shoulder.x):
            return f"{posture} (Arms Crossed)"
        return posture

    def process_video(self, 
                     video_path: str, 
                     save_frames: bool = False, 
                     frames_output_folder: Optional[str] = None) -> Tuple[str, Dict, Dict]:  # Fixed return type
        """
        Process video for mock interview analysis.
        
        Args:
            video_path: Path to input video file
            save_frames: Whether to save annotated frames
            frames_output_folder: Directory to save frames (if save_frames=True)
            
        Returns:
            tuple: (csv_path, summary, feedback)
        """
        try:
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
                pose_results = self.pose.process(rgb_frame)
                face_results = self.face_mesh.process(rgb_frame)

                # Fixed check for pose landmarks
                if pose_results.pose_landmarks:
                    frame_height, frame_width = frame.shape[:2]
                    
                    # Fixed check for face landmarks
                    face_landmark = face_results.multi_face_landmarks[0] if face_results.multi_face_landmarks else None
                    
                    # Analyze features
                    eye_contact = self.check_eye_contact(
                        pose_results.pose_landmarks.landmark, 
                        face_landmark,
                        frame_width
                    )
                    posture, confidence = self.analyze_posture(
                        pose_results.pose_landmarks.landmark, 
                        frame_width, 
                        frame_height
                    )
                    
                    # Store metrics
                    timestamp = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
                    posture_data.append({
                        "frame": frame_count,
                        "timestamp": round(timestamp, 2),
                        "eye_contact": eye_contact,
                        "posture": posture,
                        "posture_confidence": round(confidence, 2),
                        "body_language_score": round(confidence * (1 if eye_contact else 0.8), 2)
                    })

                    # Save annotated frame if requested
                    if save_frames and frames_output_folder:
                        self._draw_analysis_frame(frame, pose_results, face_results, posture, eye_contact)
                        frame_path = os.path.join(frames_output_folder, f"frame_{frame_count}.jpg")
                        cv2.imwrite(frame_path, frame)

            # Generate output
            csv_path = self._save_analysis_results(posture_data)
            summary = self._generate_summary(posture_data)
            feedback = self._generate_feedback(csv_path)
            
            cap.release()
            return csv_path, summary, feedback
        except Exception as e:
            logger.error(f"Error processing video: {e}")
            return "", {}, {"feedback": "Error processing video."}  # Fixed return value structure

    def _draw_analysis_frame(self, 
                           frame: np.ndarray, 
                           pose_results, 
                           face_results, 
                           posture: str, 
                           eye_contact: bool):
        """Draw analysis annotations on frame."""
        # Draw pose landmarks
        self.mp_drawing.draw_landmarks(
            frame, pose_results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)
        
        # Draw face landmarks if available
        if face_results.multi_face_landmarks:
            self.mp_drawing.draw_landmarks(
                frame, 
                face_results.multi_face_landmarks[0],
                self.mp_face_mesh.FACEMESH_CONTOURS
            )
        
        # Add text annotations
        text_params = {
            "fontFace": cv2.FONT_HERSHEY_SIMPLEX,
            "fontScale": 0.7,
            "color": (0, 255, 0),
            "thickness": 2
        }
        
        cv2.putText(frame, f"Posture: {posture}", (20, 40), **text_params)
        cv2.putText(frame, f"Eye Contact: {'Yes' if eye_contact else 'No'}", (20, 70), **text_params)
        cv2.putText(frame, "Mock Interview Analysis", (20, frame.shape[0]-30), 
                   **{**text_params, "color": (255, 255, 255)})

    def _save_analysis_results(self, posture_data: List[Dict]) -> str:
        """Save analysis data to CSV."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"interview_analysis_{timestamp}_{uuid.uuid4().hex[:8]}.csv"
        output_path = os.path.join(self.output_folder, filename)
        
        pd.DataFrame(posture_data).to_csv(output_path, index=False)
        return output_path

    def _generate_summary(self, posture_data: List[Dict]) -> Dict:
        """Generate interview performance statistics."""
        # Handle empty data case
        if not posture_data:
            return {
                "total_frames_analyzed": 0,
                "eye_contact_percentage": 0.0,
                "posture_breakdown": {},
                "average_confidence": 0.0,
                "body_language_score": 0.0
            }
            
        df = pd.DataFrame(posture_data)
        
        return {
            "total_frames_analyzed": len(posture_data),
            "eye_contact_percentage": round(df["eye_contact"].mean() * 100, 2),
            "posture_breakdown": df["posture"].value_counts().to_dict(),
            "average_confidence": round(df["posture_confidence"].mean(), 2),
            "body_language_score": round(df["body_language_score"].mean() * 100, 1)
        }

    def _generate_feedback(self, csv_path: str) -> Dict:  # Fixed return type
        """Generate behavioral feedback from analysis data."""  
        try:
            # Load the CSV data
            df = pd.read_csv(csv_path)
            
            # Calculate metrics
            metrics = {
                'eye_contact': df['eye_contact'].mean() * 100,
                'posture_score': df['posture_confidence'].mean() * 100,
                'body_score': df['body_language_score'].mean() * 100
            }
            total_score = (metrics['eye_contact'] * 0.40 + 
                          metrics['posture_score'] * 0.30 + 
                          metrics['body_score'] * 0.30)

            
            # Generate feedback prompt
            prompt = f"""
            You are an AI interviewer providing feedback on behavioral cues observed during the interview focusing on: 
                - Eye Contact: {metrics['eye_contact']:.1f}% of the time
                - Posture Score: {metrics['posture_score']:.1f}/100
                - Body Language Score: {metrics['body_score']:.1f}/100
            * Use friendly, supportive language and speak directly to the candidate using 'you'."
            Avoid any generic framing like 'here is the 'feedback '."Be no more than 2–3 short sentences (max 45–50 words)
            Please write a short paragraph of feedback evaluating the user's body-behavioural. Focus on Eye contact posture score,overall body language score. 
            Do not mention any numeric score in the feedback.
            The feedback should be short, unique, and beautifully representative with a motivational tone only 3 or 4 sentence only one paragraph.
            """

            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "Content-Type": "application/json",
                "Referer": "https://your-domain.com"  # if you have a real domain, or just a placeholder
            }
            payload = {
                "model": "gpt-4",  # or "anthropic/claude-3-opus-20240229"
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 200,
            }

            response = requests.post(url, headers=headers, json=payload, timeout=10)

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
                "score": total_score
                
            }

        except Exception as e:
            # Log the error and return a fallback message
            logger.error(f"Feedback generation failed: {str(e)}")
            return {
                "feedback": "Behavioral feedback could not be generated at this time.",
                "score": 0.0,
            }
