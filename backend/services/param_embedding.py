import time
import httpx
import numpy as np

from backend.config import (
    PARAM_API_KEY,
    PARAM_API_URL,
    PARAM_MODEL,
    EMBEDDING_DIM
)

MAX_RETRIES = 3

client = httpx.Client(
    timeout=httpx.Timeout(60.0, connect=15.0),
    headers={
        "Authorization": f"Bearer {PARAM_API_KEY}",
        "Content-Type": "application/json"
    }
)


def get_embedding(text: str) -> np.ndarray:

    if not text.strip():
        raise ValueError("Input text cannot be empty")

    payload = {
        "model": PARAM_MODEL,
        "input": text
    }

    for attempt in range(MAX_RETRIES):

        try:
            response = client.post(
                PARAM_API_URL,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            vector = np.array(
                result["data"][0]["embedding"],
                dtype=np.float32
            )

            if vector.shape != (EMBEDDING_DIM,):
                raise ValueError(
                    "Unexpected embedding dimensions"
                )

            if not np.all(np.isfinite(vector)):
                raise ValueError(
                    "Invalid embedding values"
                )

            return vector

        except (
            httpx.TransportError,
            httpx.HTTPStatusError
        ) as error:

            if isinstance(error, httpx.HTTPStatusError):
                status = error.response.status_code

                if status not in (
                    429, 500, 502, 503, 504
                ):
                    raise

            if attempt == MAX_RETRIES - 1:
                raise

            wait_time = 2 ** attempt

            print(
                f"Request failed. "
                f"Retrying in {wait_time}s "
                f"({attempt + 1}/{MAX_RETRIES - 1})"
            )

            time.sleep(wait_time)


def cosine_similarity(
    vector_a: np.ndarray,
    vector_b: np.ndarray
) -> float:

    denominator = (
        np.linalg.norm(vector_a)
        * np.linalg.norm(vector_b)
    )

    if denominator == 0:
        return 0.0

    return float(
        np.dot(vector_a, vector_b) / denominator
    )
