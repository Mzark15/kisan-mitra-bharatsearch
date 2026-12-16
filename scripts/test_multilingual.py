import time

from backend.services.param_embedding import (
    get_embedding,
    cosine_similarity
)

texts = {
    "English": "Rice leaves have brown circular spots",
    "Hindi": "धान के पत्तों पर गोल भूरे धब्बे हैं",
    "Marathi": "भाताच्या पानांवर गोल तपकिरी डाग आहेत",
    "Tamil": "நெல் இலைகளில் வட்டமான பழுப்பு நிறப் புள்ளிகள் உள்ளன",
    "Unrelated": "How to repair a motorcycle"
}

embeddings = {}

print("Generating Param 2 embeddings...\n")

for language, text in texts.items():

    start = time.perf_counter()

    embeddings[language] = get_embedding(text)

    elapsed = time.perf_counter() - start

    print(
        f"{language}: "
        f"{embeddings[language].shape}, "
        f"{elapsed:.3f}s"
    )

print("\nCosine similarity with English query")
print("-" * 45)

reference = embeddings["English"]

for language, vector in embeddings.items():

    score = cosine_similarity(reference, vector)

    print(f"{language:12s}: {score:.4f}")

print("\nMultilingual test completed.")
