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
- FFmpeg (for video/audio processing)
- [Download FFmpeg ZIP](https://drive.google.com/file/d/1wBVqsZZttLFTxvZizD1beh0H8py0aTAj/view?usp=drive_link) and add to PATH

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/mock-interview-system.git
   cd mock-interview-system


    mock-interview-/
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