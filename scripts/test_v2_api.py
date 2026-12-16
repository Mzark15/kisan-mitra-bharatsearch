import httpx

URL = "http://localhost:8000/api/v1/search"

queries = [

    (
        "English",
        "Brown circular spots on rice leaves"
    ),

    (
        "Hindi",
        "धान के पत्तों के किनारे सूख रहे हैं"
    ),

    (
        "Marathi",
        "भाताची वाढ खुंटली असून पाने नारिंगी झाली आहेत"
    ),

    (
        "Tamil",
        "நெல் செடியின் நடுத்தண்டு உலர்ந்து விட்டது"
    ),

    (
        "Unsupported crop",
        "Wheat leaves have orange rust pustules"
    ),

    (
        "Unsupported topic",
        "What is the market price of rice"
    ),

    (
        "Unrelated",
        "How to repair a motorcycle"
    )
]

with httpx.Client(timeout=180) as client:

    for label, query in queries:

        response = client.post(
            URL,

            json={
                "query": query,
                "top_k": 3
            }
        )

        response.raise_for_status()

        data = response.json()

        print("\n" + "=" * 65)

        print("Test:", label)

        print("Query:", query)

        print(
            "Domain:",
            data["domain_validation"]["reason"]
        )

        print(
            "Relevant:",
            data["is_relevant"]
        )

        print(
            "Embedding calls:",
            data["embedding_calls"]
        )

        print(
            "Latency:",
            data["total_latency_ms"],
            "ms"
        )

        print("Message:", data["message"])

        for result in data["results"]:

            print(
                result["rank"],
                result["id"],
                result["name"],
                result["similarity"]
            )

            print(
                "Knowledge status:",
                result["knowledge"]["status"]
            )

print("\nV2 API smoke tests completed.")
