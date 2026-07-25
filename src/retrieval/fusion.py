"""
Fusión de rankings mediante
Reciprocal Rank Fusion (RRF).
"""


def reciprocal_rank_fusion(
    *rankings: list[dict[str, object]],
    top_k: int = 5,
    k: int = 60,
) -> list[dict[str, object]]:
    """
    Fusiona múltiples rankings sin comparar
    directamente los scores individuales.
    """

    by_id: dict[str, dict[str, object]] = {}
    scores: dict[str, float] = {}

    for ranking in rankings:

        if not ranking:
            continue

        for position, item in enumerate(
            ranking,
            start=1,
        ):

            chunk_id = str(
                item["chunk_id"]
            )

            by_id[chunk_id] = item

            scores[chunk_id] = (
                scores.get(chunk_id, 0.0)
                + 1 / (k + position)
            )

    ordered_ids = sorted(
        scores,
        key=scores.get,
        reverse=True,
    )[:top_k]

    return [
        {
            **by_id[chunk_id],
            "rrf_score": round(
                scores[chunk_id],
                6,
            ),
        }
        for chunk_id in ordered_ids
    ]