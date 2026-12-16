from backend.services.retrieval import RetrievalService

service = RetrievalService()

print("\nKisan Mitra - BharatSearch")
print("Powered by BharatGen Param 2")
print("Development dataset - not verified advice")
print("Type 'exit' to stop.\n")

while True:

    query = input("\nEnter your symptom: ").strip()

    if query.lower() == "exit":
        break

    if not query:
        continue

    try:
        response = service.search(
            query=query,
            top_k=3
        )

        print("\nTop matching conditions")
        print("-" * 45)

        for result in response["results"]:

            print(f"\nRank: {result['rank']}")
            print(f"Condition: {result['name']}")
            print(f"Category: {result['category']}")
            print(f"Similarity: {result['similarity']}")
            print(f"Description: {result['text']}")

        print("\nPerformance")
        print("-" * 45)

        print(
            "Embedding latency:",
            response["embedding_latency_ms"],
            "ms"
        )

        print(
            "Retrieval latency:",
            response["retrieval_latency_ms"],
            "ms"
        )

        print(
            "Total latency:",
            response["total_latency_ms"],
            "ms"
        )

    except Exception as error:
        print(f"Search failed: {type(error).__name__}")
