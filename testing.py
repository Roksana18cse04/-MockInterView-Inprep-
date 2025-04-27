import os

# Fix for Windows: Set HOME if not exists
if "HOME" not in os.environ:
    os.environ["HOME"] = os.environ.get("USERPROFILE", "")

from clarifai.client.model import Model
from pydub import AudioSegment

# Define your audio file path
audio_path = 'data/audio/interview.mp3'

# Convert MP3 to WAV format using pydub
wav_audio_path = audio_path.replace('.mp3', '.wav')
audio = AudioSegment.from_mp3(audio_path)
audio.export(wav_audio_path, format='wav')

# Now read the WAV file as bytes
with open(wav_audio_path, "rb") as f:
    audio_bytes = f.read()

# Define your model
model_url = "https://clarifai.com/openai/whisper/models/whisper-large-v2"
model = Model(url=model_url, pat="204dc76c3d2a4e0a8d99bbdf76f09f53")

# Predict by bytes
model_prediction = model.predict_by_bytes(audio_bytes, input_type="audio")

# Print the transcription
print(model_prediction.outputs[0].data.text.raw)

