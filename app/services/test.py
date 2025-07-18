import torch

import utils.transport
import utils.session
print("🔍 Built with CUDA:", torch.version.cuda)
print("✅ CUDA available:", torch.cuda.is_available())

if torch.cuda.is_available():
    print("🚀 GPU device:", torch.cuda.get_device_name(0))
else:
    print("❌ GPU not available. Using CPU.")

