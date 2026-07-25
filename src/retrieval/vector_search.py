"""
Búsqueda semántica kNN sobre los chunks
indexados en Elasticsearch.
"""

from src.search.elastic_client import obtener_cliente
from src.search.index_manager import INDEX_NAME
from src.retrieval.embedder import embed_query


CAMPOS_METADATA = (
    "document_id",
    "titulo",
    "area",
    "nivel_acceso",
    "tipo",
    "version",
    "estado",
    "fecha",
    "fuente",
    "archivo",
    "ruta_archivo",
)


def _hit_a_resultado(
    hit: dict[str, object],
) -> dict[str, object]:
    """
    Convierte un hit de Elasticsearch
    al formato usado por retrieval.
    """

    fuente = hit["_source"]

    return {
        "chunk_id": fuente["chunk_id"],
        "content": fuente["contenido"],
        "metadata": {
            campo: fuente[campo]
            for campo in CAMPOS_METADATA
            if campo in fuente
        },
        "vector_score": round(
            float(hit["_score"]),
            6,
        ),
    }


def search_vectors(
    query: str,
    top_k: int = 10,
) -> list[dict[str, object]]:
    """
    Recupera los chunks semánticamente más
    cercanos a la consulta mediante kNN.
    """

    if not query or not query.strip():
        return []

    if top_k <= 0:
        return []

    cliente = obtener_cliente()

    query_vector = embed_query(
        query.strip()
    )

    respuesta = cliente.search(
        index=INDEX_NAME,
        knn={
            "field": "embedding",
            "query_vector": query_vector,
            "k": top_k,
            "num_candidates": max(
                top_k * 10,
                50,
            ),
            "filter": {
                "term": {
                    "estado": "vigente",
                }
            },
        },
        size=top_k,
    )

    return [
        _hit_a_resultado(hit)
        for hit in respuesta["hits"]["hits"]
    ]