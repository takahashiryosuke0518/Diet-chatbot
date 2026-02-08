import os
from dotenv import load_dotenv

load_dotenv()

# ====== Model ======
MODEL_ID = os.getenv("MODEL_ID", "google/gemma-3-12b-it")
MAX_NEW_TOKENS = int(os.getenv("MAX_NEW_TOKENS", "256"))

# ====== LINE ======
CHANNEL_ACCESS_TOKEN = os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
CHANNEL_SECRET = os.environ["LINE_CHANNEL_SECRET"]

# ====== HF cache (optional) ======
os.environ.setdefault("HF_HOME", os.path.expanduser("~/.cache/huggingface"))
os.environ.setdefault("HF_HUB_CACHE", os.path.join(os.environ["HF_HOME"], "hub"))
os.environ.setdefault("TRANSFORMERS_CACHE", os.path.join(os.environ["HF_HOME"], "transformers"))

