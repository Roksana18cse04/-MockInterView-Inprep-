# app/services/body_analysis.py
import cv2
import mediapipe as mp
import pandas as pd
import os
import uuid
from datetime import datetime
from clarifai.client.model import Model  # Add this import for Clarifai

class BodyAnalysisService:
    def __init__(self, output_folder):
        self.output_folder = output_folder
        os.makedirs(output_folder, exist_ok=True)
        
        # Initialize MediaPipe components
        self.mp_pose = mp.solutions.pose
        self.mp_face_mesh = mp.solutions.face_mesh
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
    
    def check_eye_contact(self, landmarks, face_landmarks, frame_width):
        """Enhanced eye contact detection using both pose and face landmarks"""
        # Use pose landmarks for head orientation
        nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
        left_eye = landmarks[self.mp_pose.PoseLandmark.LEFT_EYE]
        
        # Use face mesh for precise eye detection
        if face_landmarks:
            left_iris = face_landmarks.landmark[468]  # Left iris center
            right_iris = face_landmarks.landmark[473]  # Right iris center
            iris_center_x = (left_iris.x + right_iris.x) / 2
            deviation = abs(iris_center_x - 0.5) * frame_width
            return deviation < 25  # More precise threshold
        
        # Fallback to pose-based detection
        eye_center_x = (nose.x + left_eye.x) / 2
        deviation = abs(eye_center_x - 0.5) * frame_width
        return deviation < 30

    def analyze_posture(self, landmarks, frame_width, frame_height):
        """Enhanced posture analysis for interview scenarios"""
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

        # Interview-specific posture classification
        if shoulder_slope < 0.08 and hip_slope < 0.08:
            posture = "Excellent Interview Posture"
            confidence = 0.95
        elif shoulder_slope > 0.25 or hip_slope > 0.25:
            posture = "Poor Posture (Needs Improvement)"
            confidence = 0.5
        else:
            posture = "Acceptable Posture"
            confidence = 0.75

        # Enhanced arm crossing detection
        wrist_distance = abs(left_wrist.x - right_wrist.x) * frame_width
        if wrist_distance < 0.15 * frame_width:  # Arms close together
            posture += " (Closed Body Language)"
            confidence *= 0.85
        elif (left_wrist.x > right_shoulder.x) or (right_wrist.x < left_shoulder.x):
            posture += " (Arms Crossed)"
            confidence *= 0.8

        return posture, confidence
    
    def process_video(self, video_path, save_frames=False, frames_output_folder=None):
        """
        Enhanced video processing for mock interview analysis
        
        Returns:
            tuple: (csv_path, summary, feedback) 
                   - csv_path: Path to analysis CSV
                   - summary: Statistics dictionary
                   - feedback: Generated interview feedback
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
            pose_results = self.pose.process(rgb_frame)
            face_results = self.face_mesh.process(rgb_frame)

            if pose_results.pose_landmarks:
                h, w = frame.shape[:2]
                
                # Analyze features with enhanced detection
                eye_contact = self.check_eye_contact(
                    pose_results.pose_landmarks.landmark, 
                    face_results.multi_face_landmarks[0] if face_results.multi_face_landmarks else None,
                    w
                )
                posture, confidence = self.analyze_posture(
                    pose_results.pose_landmarks.landmark, w, h
                )
                
                # Store enhanced metrics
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

        # Generate output files
        csv_path = self._save_analysis_results(posture_data)
        summary = self._generate_summary(posture_data)
        feedback = self.generate_feedback_with_clarifai(csv_path)
        
        cap.release()
        return csv_path, summary, feedback

    def _draw_analysis_frame(self, frame, pose_results, face_results, posture, eye_contact):
        """Helper to draw analysis annotations on frame"""
        # Draw pose landmarks
        mp.solutions.drawing_utils.draw_landmarks(
            frame, pose_results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)
        
        # Draw face landmarks if available
        if face_results.multi_face_landmarks:
            mp.solutions.drawing_utils.draw_landmarks(
                frame, 
                face_results.multi_face_landmarks[0],
                self.mp_face_mesh.FACEMESH_CONTOURS
            )
        
        # Add text annotations
        cv2.putText(frame, f"Posture: {posture}", (20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Eye Contact: {'Yes' if eye_contact else 'No'}", (20, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Mock Interview Analysis", (20, frame.shape[0]-30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    def _save_analysis_results(self, posture_data):
        """Save analysis data to CSV"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"interview_analysis_{timestamp}_{uuid.uuid4().hex[:8]}.csv"
        output_path = os.path.join(self.output_folder, filename)
        
        df = pd.DataFrame(posture_data)
        df.to_csv(output_path, index=False)
        return output_path

    def _generate_summary(self, posture_data):
        """Generate interview performance statistics"""
        df = pd.DataFrame(posture_data)
        
        return {
            "total_frames_analyzed": len(posture_data),
            "eye_contact_percentage": round(df["eye_contact"].mean() * 100, 2),
            "posture_breakdown": df["posture"].value_counts().to_dict(),
            "average_confidence": round(df["posture_confidence"].mean(), 2),
            "body_language_score": round(df["body_language_score"].mean() * 100, 1)
        }
