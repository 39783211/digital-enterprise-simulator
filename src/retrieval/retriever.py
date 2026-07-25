"""
Orquestación del retrieval híbrido:

Elasticsearch
    ↓
BM25 + búsqueda vectorial
    ↓
Reciprocal Rank Fusion
    ↓
RBAC
    ↓
Chunks autorizados
"""

from src.retrieval.bm25_search import search_bm25
from src.retrieval.fusion import reciprocal_rank_fusion
from src.retrieval.vector_search import search_vectors
from src.security.rbac import validar_acceso_documento


def authorized_chunks(
    user_id: str,
    chunks: list[dict[str, object]],
) -> list[dict[str, object]]:
    """
    Filtra los chunks recuperados y conserva únicamente
    aquellos que el usuario tiene permiso para leer.
    """

    autorizados: list[dict[str, object]] = []

    for chunk in chunks:
        metadata = chunk.get("metadata")

        if not isinstance(metadata, dict):
            continue

        resultado_validacion = validar_acceso_documento(
            user_id,
            metadata,
            "leer",
        )

        autorizado = bool(resultado_validacion[0])

        if autorizado:
            autorizados.append(chunk)

    return autorizados


def hybrid_search(
    question: str,
    user_id: str,
    top_k: int = 5,
    candidates: int = 20,
) -> list[dict[str, object]]:
    """
    Ejecuta retrieval híbrido y aplica el control de acceso.

    Flujo:

    1. Búsqueda vectorial.
    2. Búsqueda léxica BM25.
    3. Fusión de rankings mediante RRF.
    4. Validación RBAC.
    5. Selección de los mejores resultados autorizados.
    """

    if not question or not question.strip():
        return []

    if not user_id or not user_id.strip():
        return []

    if top_k <= 0:
        return []

    candidates = max(candidates, top_k)

    vector_results = search_vectors(
        question.strip(),
        top_k=candidates,
    )

    bm25_results = search_bm25(
        question.strip(),
        top_k=candidates,
    )

    fused_results = reciprocal_rank_fusion(
        vector_results,
        bm25_results,
        top_k=candidates,
    )

    authorized_results = authorized_chunks(
        user_id.strip(),
        fused_results,
    )

    return authorized_results[:top_k]