import os
os.environ['HOME'] = os.environ['USERPROFILE']  # Fix for Windows

from clarifai.client.model import Model
import pandas as pd

# Function to generate feedback using Clarifai's Llama-3 model
def generate_feedback_with_clarifai(csv_path):
    # Load and analyze CSV data
    df = pd.read_csv(csv_path)
    
    # Aggregate metrics
    avg_posture = df["posture_score"].mean()
    arms_crossed_pct = df["arms_crossed"].mean() * 100
    
    # Prepare the prompt for Clarifai
    prompt = f"""Analyze this interview body language data and provide constructive feedback:
    - Posture: {'Upright' if avg_posture < 0.5 else 'Slouched'} ({avg_posture:.1f} score)
    - Arms Crossed: {arms_crossed_pct:.1f}% of the time
    - Eye Contact: Moderate (from frame analysis)
    
    Provide 2-3 sentences of feedback. Start with a positive observation, then give one specific improvement suggestion. Keep it professional and encouraging."""

    # Clarifai Model Setup
    model_url = "https://clarifai.com/meta/Llama-3/models/Llama-3_2-3B-Instruct"
    pat = "a6a6a7f4586f40038b793344698e8401"  # Replace with your actual PAT
    
    try:
        # Get prediction from Clarifai
        model_prediction = Model(url=model_url, pat=pat).predict_by_bytes(prompt.encode())
        feedback = model_prediction.outputs[0].data.text.raw
        
        # Clean up the feedback (remove any extra prompts or artifacts)
        feedback = feedback.replace(prompt, "").strip()
        return feedback
    except Exception as e:
        print(f"Error generating feedback: {e}")
        return "Could not generate feedback at this time."

# Example usage
if __name__ == "__main__":
    feedback = generate_feedback_with_clarifai("C:/Users/Roksana Akter/Desktop/MockInterview/data/bodyanalysis/posture_analysis_20250423_175447_33678e9e.csv")
    print("\n=== Body Language Feedback ===")
    print(feedback)