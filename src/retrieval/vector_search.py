"""Búsqueda semántica (kNN) sobre los chunks indexados en Elasticsearch."""

from src.retrieval.elasticsearch_client import obtener_cliente
from src.retrieval.embedder import embed_query
from src.retrieval.index_manager import INDEX_NAME

CAMPOS_METADATA = ("document_id", "titulo", "area", "nivel_acceso", "tipo", "version", "estado", "fecha", "fuente", "archivo")


def _hit_a_resultado(hit: dict[str, object]) -> dict[str, object]:
    fuente = hit["_source"]
    return {
        "chunk_id": fuente["chunk_id"],
        "content": fuente["contenido"],
        "metadata": {campo: fuente[campo] for campo in CAMPOS_METADATA if campo in fuente},
        "vector_score": round(hit["_score"], 6),
    }


def search_vectors(query: str, top_k: int = 10) -> list[dict[str, object]]:
    """Recupera los chunks semánticamente más cercanos a la consulta vía kNN.

    Embebe la consulta con el mismo modelo (intfloat/multilingual-e5-base) que
    se usó para indexar los chunks y ejecuta una búsqueda kNN sobre el campo
    ``embedding`` en Elasticsearch, restringida a documentos vigentes.
    """
    cliente = obtener_cliente()
    query_vector = embed_query(query)

    respuesta = cliente.search(
        index=INDEX_NAME,
        knn={
            "field": "embedding",
            "query_vector": query_vector,
            "k": top_k,
            "num_candidates": max(top_k * 10, 50),
            "filter": {"term": {"estado": "vigente"}},
        },
        size=top_k,
    )

    return [_hit_a_resultado(hit) for hit in respuesta["hits"]["hits"]]
