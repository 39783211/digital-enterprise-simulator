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

        print("\n==============================")
        print("Usuario:", user_id)
        print("Chunk:", chunk)
        print("Metadata:", metadata)

        if not isinstance(metadata, dict):
            print("❌ El chunk no tiene metadata válida.")
            continue

        resultado_validacion = validar_acceso_documento(
            user_id,
            metadata,
            "leer",
        )

        print("Resultado RBAC:", resultado_validacion)
        print("Tipo:", type(resultado_validacion))

        autorizado = bool(resultado_validacion[0])

        if autorizado:
            print("✅ AUTORIZADO")
            autorizados.append(chunk)
        else:
            print("⛔ BLOQUEADO")

    return autorizados
def _obtener_score_relevancia(
    chunk: dict[str, object],
) -> float:
    """
    Obtiene el score más útil disponible para comparar relevancia.

    Prioridad:
    1. BM25
    2. score vectorial
    3. RRF
    """

    for campo in (
        "bm25_score",
        "vector_score",
        "rrf_score",
        "score",
    ):
        valor = chunk.get(campo)

        try:
            if valor is not None:
                return float(valor)
        except (TypeError, ValueError):
            continue

    return 0.0

def hybrid_search(
    question: str,
    user_id: str,
    top_k: int = 5,
    candidates: int = 20,
    min_relevance_ratio: float = 0.35,
) -> list[dict[str, object]]:
    """
    Ejecuta retrieval híbrido, aplica RBAC y evita responder
    con documentos autorizados pero poco relacionados.

    Si los documentos más relevantes están bloqueados y los
    documentos autorizados restantes tienen una relevancia
    demasiado baja, devuelve una lista vacía.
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

    if not fused_results:
        return []

    authorized_results = authorized_chunks(
        user_id.strip(),
        fused_results,
    )

    if not authorized_results:
        return []

    mejor_score_global = max(
        _obtener_score_relevancia(chunk)
        for chunk in fused_results
    )

    mejor_score_autorizado = max(
        _obtener_score_relevancia(chunk)
        for chunk in authorized_results
    )

    if mejor_score_global > 0:
        ratio_relevancia = (
            mejor_score_autorizado / mejor_score_global
        )

        print("\n--- CONTROL DE RELEVANCIA ---")
        print("Mejor score global:", mejor_score_global)
        print(
            "Mejor score autorizado:",
            mejor_score_autorizado,
        )
        print(
            "Ratio de relevancia:",
            round(ratio_relevancia, 3),
        )

        if ratio_relevancia < min_relevance_ratio:
            print(
                "⛔ No se utilizarán documentos autorizados "
                "por baja relevancia."
            )
            return []

    return authorized_results[:top_k]