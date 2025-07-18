import subprocess
import os

def convert_audio_to_wav(input_path, output_path=None, sample_rate=16000):
    # If no output path given, make one automatically
    if output_path is None:
        base, _ = os.path.splitext(input_path)
        output_path = f"{base}_converted.wav"
    
    command = [
        "ffmpeg",
        "-y",                  # overwrite output file without asking
        "-i", input_path,       # input file
        "-ar", str(sample_rate),# audio sampling rate
        "-ac", "1",             # number of audio channels: 1 = mono
        "-c:a", "pcm_s16le",    # audio codec: WAV 16-bit PCM
        output_path
    ]

    try:
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"Conversion successful! Saved as: {output_path}")
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"Error during audio conversion: {e}")
        return None
    
import time
from faster_whisper import WhisperModel

# Load the medium model globally for reuse (more accurate but heavier)
model = WhisperModel("small", device="cuda", compute_type="float32")

def transcribe_audio_to_text(audio_path: str) -> str:
    start = time.time()
    
    # Convert to WAV if needed (make sure you have this function)
    wav_audio_path = convert_audio_to_wav(audio_path)
    
    # Transcribe audio using the medium model
    segments_generator, info = model.transcribe(wav_audio_path)
    
    segments = list(segments_generator)
    
    print(f"Detected language: {info.language}")
    for segment in segments:
        print(f"[{segment.start:.2f} -> {segment.end:.2f}] {segment.text}")
    
    transcript = " ".join(segment.text for segment in segments)
    
    end = time.time()
    print(f"Transcription took {end - start:.2f} seconds")
    
    return transcript
