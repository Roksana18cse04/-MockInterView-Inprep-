import os
from pathlib import Path

class Config:
    PROJECT_NAME = "Video to Audio Converter"
    VERSION = "1.0"
    ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # Max file size in bytes (100MB)

    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    DATA_DIR = os.path.join(BASE_DIR, "data")

    # Update the path for the frames directory
    FRAMES_FOLDER = "data/frames"
    BODY_ANALYSIS_FOLDER = "data/bodyanalysis"
    CSV_PATH = "data/bodyanalysis"
    FEEDBACK_BEHAVIORAL_PATH = "data/feedbackBehavioral"

    TEMP_VIDEO_PATH = "data/video"
    TEMP_AUDIO_PATH = "data/audio"

    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")

class DevelopmentConfig(Config):
    DEBUG = True
    ENV = 'development'

class ProductionConfig(Config):
    DEBUG = False
    ENV = 'production'

import cloudinary

cloudinary.config(
  cloud_name = 'dymow3weu',
  api_key = '861532457114872',
  api_secret = 'FqeVniWSj6ljV6fK0LOF_Ur2MiE'
)


config = DevelopmentConfig  # Set the environment here (Development/Production)
