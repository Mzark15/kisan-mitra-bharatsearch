def reciprocal_rank_fusion(
    semantic_results,
    keyword_results,
    semantic_weight=0.7,
    keyword_weight=0.3,
    k=60,
    top_k=3
):

    fused = {}

    for result in semantic_results:

        disease_id = result["id"]

        fused[disease_id] = result.copy()

        fused[disease_id]["semantic_rank"] = (
            result["rank"]
        )

        fused[disease_id]["bm25_rank"] = None
        fused[disease_id]["bm25_score"] = 0.0

        fused[disease_id]["hybrid_score"] = (
            semantic_weight /
            (k + result["rank"])
        )

    for result in keyword_results:

        disease_id = result["id"]

        if disease_id not in fused:
            continue

        fused[disease_id]["bm25_rank"] = (
            result["rank"]
        )

        fused[disease_id]["bm25_score"] = (
            result["bm25_score"]
        )

        fused[disease_id]["hybrid_score"] += (
            keyword_weight /
            (k + result["rank"])
        )

    ranked = sorted(
        fused.values(),
        key=lambda item: item["hybrid_score"],
        reverse=True
    )[:top_k]

    for rank, result in enumerate(ranked, 1):

        result["rank"] = rank

        result["hybrid_score"] = round(
            result["hybrid_score"], 8
        )

    return ranked
