"""Orquestación de retrieval híbrido: Elasticsearch -> fusión -> RBAC."""

from src.retrieval.bm25_search import search_bm25
from src.retrieval.fusion import reciprocal_rank_fusion
from src.retrieval.vector_search import search_vectors
from src.security.rbac import validar_acceso_documento


def authorized_chunks(user_id: str, chunks: list[dict[str, object]]) -> list[dict[str, object]]:
    """Filtra los chunks recuperados dejando solo los autorizados para el usuario."""
    return [chunk for chunk in chunks if validar_acceso_documento(user_id, chunk["metadata"], "leer")[0]]


def hybrid_search(question: str, user_id: str, top_k: int = 5, candidates: int = 20) -> list[dict[str, object]]:
    """Recupera chunks relevantes desde Elasticsearch, los fusiona y aplica RBAC.

    El orden sigue el pipeline del equipo: Elasticsearch (semántico + léxico)
    -> fusión de rankings -> RBAC -> chunks autorizados. RBAC se evalúa sobre
    los candidatos ya rankeados, no sobre el corpus completo, para no pagar el
    costo de autorizar documentos que ni siquiera son relevantes.
    """
    vector_results = search_vectors(question, top_k=candidates)
    bm25_results = search_bm25(question, top_k=candidates)
    fused = reciprocal_rank_fusion(vector_results, bm25_results, top_k=candidates)
    return authorized_chunks(user_id, fused)[:top_k]
