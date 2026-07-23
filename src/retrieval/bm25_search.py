"""Búsqueda léxica BM25 sobre los chunks indexados en Elasticsearch.

Elasticsearch usa BM25 como similitud por defecto para campos de texto, así
que este módulo delega la puntuación léxica al motor en lugar de reimplementar
BM25 localmente.
"""

from src.retrieval.elasticsearch_client import obtener_cliente
from src.retrieval.index_manager import INDEX_NAME

CAMPOS_METADATA = ("document_id", "titulo", "area", "nivel_acceso", "tipo", "version", "estado", "fecha", "fuente", "archivo")


def _hit_a_resultado(hit: dict[str, object]) -> dict[str, object]:
    fuente = hit["_source"]
    return {
        "chunk_id": fuente["chunk_id"],
        "content": fuente["contenido"],
        "metadata": {campo: fuente[campo] for campo in CAMPOS_METADATA if campo in fuente},
        "bm25_score": round(hit["_score"], 6),
    }


def search_bm25(query: str, top_k: int = 10) -> list[dict[str, object]]:
    """Recupera los chunks con mayor puntuación BM25 para la consulta."""
    cliente = obtener_cliente()

    respuesta = cliente.search(
        index=INDEX_NAME,
        query={
            "bool": {
                "should": [
                    {"match": {"titulo": {"query": query, "boost": 3}}},
                    {"match": {"contenido": {"query": query, "boost": 1}}},
                ],
                "minimum_should_match": 1,
                "filter": [{"term": {"estado": "vigente"}}],
            }
        },
        size=top_k,
    )

    return [_hit_a_resultado(hit) for hit in respuesta["hits"]["hits"]]
