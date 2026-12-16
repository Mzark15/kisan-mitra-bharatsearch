import os
import time
import httpx
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

API_KEY = os.getenv("PARAM_API_KEY")
API_URL = os.getenv("PARAM_API_URL")
MODEL = os.getenv("PARAM_MODEL")

if not all([API_KEY, API_URL, MODEL]):
    raise RuntimeError("Missing API configuration")

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": MODEL,
    "input": "Namaste from Param Embedding"
}

start = time.perf_counter()

response = httpx.post(
    API_URL,
    headers=headers,
    json=payload,
    timeout=60.0
)

elapsed = time.perf_counter() - start

print("Status code:", response.status_code)

if response.status_code == 200:
    result = response.json()

    print("Response fields:", list(result.keys()))

    embedding = result["data"][0]["embedding"]

    print("Model:", result.get("model", MODEL))
    print("Embedding dimensions:", len(embedding))
    print("First 10 values:", embedding[:10])
    print("Response time:", round(elapsed, 3), "seconds")
    print("API connection successful!")

else:
    print("API request failed.")
    print(response.text)
