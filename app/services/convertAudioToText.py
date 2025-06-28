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

from faster_whisper import WhisperModel
import time
def transcribe_audio_to_text(audio_path: str):
    # Load model (choose size: tiny, base, small, medium, large)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    start= time.time()
    # Convert audio to WAV format if not already in that format
    wav_audio_path = convert_audio_to_wav(audio_path)

    # Transcribe an audio file
    segments_generator, info = model.transcribe(wav_audio_path)

    # Convert generator to list
    segments = list(segments_generator)

    print(f"Detected language: {info.language}")
    for segment in segments:
        print(f"[{segment.start:.2f} -> {segment.end:.2f}] {segment.text}")

    transcript = " ".join(segment.text for segment in segments)
    end= time.time()
    print("transcribe_time------", end-start)
    return transcript  # Return the first segment's text or empty string if none found