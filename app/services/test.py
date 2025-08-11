import torch

print("Built with CUDA:", torch.version.cuda)
print("CUDA available:", torch.cuda.is_available())

if torch.cuda.is_available():
    print("PU device:", torch.cuda.get_device_name(0))
else:
    print("GPU not available. Using CPU.")

from sentence_transformers import SentenceTransformer, util
import torch

import utils.transport
import utils.session
#  Load model with GPU support
model = SentenceTransformer('all-MiniLM-L6-v2', device='cuda')

#  Sample texts to compare
sentences = [
    "AI can write code for you",
    "Artificial intelligence is capable of programming"
]

# Generate sentence embeddings
embeddings = model.encode(sentences, convert_to_tensor=True)

# Calculate cosine similarity
cosine_scores = util.pytorch_cos_sim(embeddings, embeddings)

# Print similarity matrix
print(cosine_scores)

