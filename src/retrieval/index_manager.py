"""Gestión del índice de chunks en Elasticsearch.

Este módulo crea el índice que recibe los chunks generados por el pipeline de
``src/rag`` (loader -> splitter -> embeddings) y expone las operaciones básicas
de administración: crear, contar y eliminar.
"""

from elasticsearch import helpers

from src.retrieval.elasticsearch_client import obtener_cliente
from src.retrieval.embedder import EMBEDDING_DIM

INDEX_NAME = "knowledge_chunks"

INDEX_CONFIG = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
        "analysis": {
            "analyzer": {
                "spanish_analyzer": {
                    "type": "spanish",
                }
            }
        },
    },
    "mappings": {
        "dynamic": "strict",
        "properties": {
            "chunk_id": {"type": "keyword"},
            "document_id": {"type": "keyword"},
            "chunk_index": {"type": "integer"},
            "titulo": {"type": "text", "analyzer": "spanish_analyzer"},
            "contenido": {"type": "text", "analyzer": "spanish_analyzer"},
            "embedding": {
                "type": "dense_vector",
                "dims": EMBEDDING_DIM,
                "index": True,
                "similarity": "cosine",
            },
            "area": {"type": "keyword"},
            "nivel_acceso": {"type": "integer"},
            "tipo": {"type": "keyword"},
            "version": {"type": "keyword"},
            "estado": {"type": "keyword"},
            "fecha": {"type": "date", "format": "strict_date||yyyy-MM-dd"},
            "fuente": {"type": "keyword"},
            "archivo": {"type": "keyword"},
        },
    },
}


def indice_existe() -> bool:
    """Indica si el índice de chunks ya existe."""
    return bool(obtener_cliente().indices.exists(index=INDEX_NAME))


def crear_indice(recrear: bool = False) -> None:
    """Crea el índice de chunks. Si ``recrear`` es True, lo recrea desde cero."""
    cliente = obtener_cliente()
    existe = cliente.indices.exists(index=INDEX_NAME)

    if existe and recrear:
        cliente.indices.delete(index=INDEX_NAME)
        print(f"Índice eliminado: {INDEX_NAME}")
        existe = False

    if existe:
        print(f"El índice ya existe: {INDEX_NAME}")
        return

    cliente.indices.create(index=INDEX_NAME, settings=INDEX_CONFIG["settings"], mappings=INDEX_CONFIG["mappings"])
    print(f"Índice creado: {INDEX_NAME}")


def preparar_acciones(chunks: list[dict[str, object]]):
    """Genera las acciones requeridas por ``helpers.bulk`` a partir de chunks."""
    for chunk in chunks:
        yield {
            "_op_type": "index",
            "_index": INDEX_NAME,
            "_id": chunk["chunk_id"],
            "_source": chunk,
        }


def indexar_chunks(chunks: list[dict[str, object]]) -> int:
    """Indexa en bloque una colección de chunks ya embebidos."""
    if not indice_existe():
        crear_indice()

    if not chunks:
        print("No hay chunks para indexar.")
        return 0

    cliente = obtener_cliente()
    exitosos, errores = helpers.bulk(
        cliente,
        preparar_acciones(chunks),
        refresh="wait_for",
        raise_on_error=False,
        raise_on_exception=False,
    )

    if errores:
        print(f"Errores de indexación: {len(errores)}")
        for error in errores:
            print(error)

    return exitosos


def contar_chunks() -> int:
    """Cuenta los chunks presentes en el índice."""
    if not indice_existe():
        return 0
    return int(obtener_cliente().count(index=INDEX_NAME)["count"])


def eliminar_indice() -> None:
    """Elimina el índice de chunks si existe."""
    cliente = obtener_cliente()
    if not cliente.indices.exists(index=INDEX_NAME):
        print(f"El índice no existe: {INDEX_NAME}")
        return
    cliente.indices.delete(index=INDEX_NAME)
    print(f"Índice eliminado: {INDEX_NAME}")
