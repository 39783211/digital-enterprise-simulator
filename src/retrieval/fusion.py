"""Fusión de rankings de búsqueda mediante Reciprocal Rank Fusion (RRF)."""


def reciprocal_rank_fusion(*rankings: list[dict[str, object]], top_k: int = 5, k: int = 60) -> list[dict[str, object]]:
    """Fusiona rankings sin comparar scores de escalas distintas."""
    by_id: dict[str, dict[str, object]] = {}
    scores: dict[str, float] = {}
    for ranking in rankings:
        for position, item in enumerate(ranking, start=1):
            document_id = str(item["chunk_id"])
            by_id[document_id] = item
            scores[document_id] = scores.get(document_id, 0.0) + 1 / (k + position)

    ordered_ids = sorted(scores, key=scores.get, reverse=True)[:top_k]
    return [{**by_id[document_id], "rrf_score": round(scores[document_id], 6)} for document_id in ordered_ids]
