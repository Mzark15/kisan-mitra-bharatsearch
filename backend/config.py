import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]

load_dotenv(ROOT_DIR / ".env")

PARAM_API_KEY = os.getenv("PARAM_API_KEY")
PARAM_API_URL = os.getenv("PARAM_API_URL")
PARAM_MODEL = os.getenv("PARAM_MODEL", "param2-embedding")

EMBEDDING_DIM = 2048

if not PARAM_API_KEY or not PARAM_API_URL:
    raise RuntimeError("Missing Param API configuration")
