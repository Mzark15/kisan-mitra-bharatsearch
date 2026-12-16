import re
import unicodedata
import numpy as np

from rank_bm25 import BM25Okapi


def tokenize(text):
    text = unicodedata.normalize(
        "NFC", text.casefold()
    )

    text = "".join(
        char if unicodedata.category(char)[0]
        in ("L", "M", "N") else " "
        for char in text
    )

    return text.split()


class KeywordSearch:

    def __init__(self, documents):

        self.documents = documents

        corpus = []

        for document in documents:

            text = (
                f"{document['name']} "
                f"{document['text']} "
                f"{document['category']}"
            )

            corpus.append(tokenize(text))

        self.index = BM25Okapi(corpus)

    def search(self, query, top_k=10):

        tokens = tokenize(query)

        if not tokens:
            return []

        scores = self.index.get_scores(tokens)

        indices = np.argsort(
            -scores,
            kind="stable"
        )

        results = []

        for index in indices:

            score = float(scores[index])

            if score <= 0:
                continue

            results.append({
                "id": self.documents[index]["id"],
                "name": self.documents[index]["name"],
                "bm25_score": round(score, 4),
                "rank": len(results) + 1
            })

            if len(results) >= top_k:
                break

        return results
