# Mock Interview Preparation System

![Python Version](https://img.shields.io/badge/Python-3.12.10-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green)

A comprehensive system for analyzing mock interviews with:
- Question generation
- Problem-solving feedback
- Body language analysis
- Speech and tone evaluation

## Features

- **Video Analysis**: Process interview videos for body language and speech patterns
- **Question Generation**: Generate relevant interview questions based on job roles
- **Feedback System**: Get detailed feedback on performance, body language, and answers
- **Downloadable Reports**: Export analysis results in various formats

## Installation

### Prerequisites

- Python 3.12.10
- FFmpeg**: Required for video and audio processing

---

### 📦 How to Install FFmpeg on Windows (Step-by-Step)

1. **Download FFmpeg ZIP**  
   📥 [Click here to download FFmpeg](https://drive.google.com/file/d/1wBVqsZZttLFTxvZizD1beh0H8py0aTAj/view?usp=drive_link)

2. **Extract the ZIP File**  
   - Right-click the downloaded `.zip` file and choose **"Extract All…"**
   - Extract to a permanent location, e.g., `C:\ffmpeg`

3. **Find and Copy the `bin` Folder Path**  
   - Go to `C:\ffmpeg\bin`  
   - Copy the full path from the address bar

4. **Add FFmpeg to the System PATH**  
   - Press `Win + S`, search for **"Environment Variables"**, and open it  
   - Click **"Environment Variables…"** in the System Properties window  
   - Under **System variables**, select `Path`, then click **Edit…**  
   - Click **New** and paste the path you copied  
   - Click **OK** to save and close all dialogs

5. **Verify Installation**  
   Open Command Prompt and run:

   ```bash
   ffmpeg -version

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/roksana18cse04/mock-interview-system.git
   cd mock-interview-system
   
3. Create and Activate a virtual environment
   ```bash
   python -m venv .venv
   .venv/Scripts/activate
   
5. Install all requirements
   ```bash
   pip install -r requirements.txt
   
7. Create a .env File to setup your key
   ```bash
   GROQ_API_KEY="your_GROQ_API_KEY"
   OPENROUTER_API_KEY="your_OPENROUTER_API_KEY"
   
9. Run main.py
   ```bash
   uvicorn app.main:app
This will launch the FastAPI backend locally.
   
## Project Structure
    mock-interview-/
    ├── .venv/
    ├── app/
    │   ├── api/
    │   │   └── v1/
    │   │       └── endpoints/
    │   │           └── video.py
    │   ├── core/
    │   │   └── config.py
    │   ├── schemas/
    │   ├── models/
    │   ├── services/
    │   │   ├── bodylanguage.py
    │   │   ├── framecreate.py
    │   │   ├── videototextextractaudio.py
    │   │   └── feedbackGeneratebody.py
    │   └── utils/
    ├── data/
    │   ├── audio/
    │   ├── video/
    │   ├── frame/
    │   ├── bodyanalysis/
    │   └── images/
    ├── static/
    ├── .env
    ├── README.md
    └── requirements.txt
