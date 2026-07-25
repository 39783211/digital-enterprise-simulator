"""
Gestión del índice empresarial en Elasticsearch.

Este módulo:
- crea el índice;
- define el mapping;
- carga y valida los documentos;
- indexa los documentos en bloque;
- permite contar y eliminar el índice.
"""

from collections import Counter
from pathlib import Path

from elasticsearch import helpers

from src.rag.ingest import generar_chunks
from src.search.elastic_client import obtener_cliente


INDEX_NAME = "enterprise_documents"

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_PATH = BASE_DIR / "data"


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
            "chunk_id": {
                "type": "keyword",
            },
            "chunk_index": {
                "type": "integer",
            },
            "embedding": {
                "type": "dense_vector",
                "dims": 768,
                "index": True,
                "similarity": "cosine",
            },
            "document_id": {
                "type": "keyword",
            },
            "titulo": {
                "type": "text",
                "analyzer": "spanish_analyzer",
            },
            "contenido": {
                "type": "text",
                "analyzer": "spanish_analyzer",
            },
            "area": {
                "type": "keyword",
            },
            "nivel_acceso": {
                "type": "integer",
            },
            "tipo": {
                "type": "keyword",
            },
            "version": {
                "type": "keyword",
            },
            "estado": {
                "type": "keyword",
            },
            "fecha": {
                "type": "date",
                "format": "strict_date||yyyy-MM-dd",
            },
            "fuente": {
                "type": "keyword",
            },
            "archivo": {
                "type": "keyword",
            },
            "ruta_archivo": {
                "type": "keyword",
            },
        },
    },
}


def indice_existe() -> bool:
    """
    Indica si el índice empresarial ya existe.
    """

    cliente = obtener_cliente()

    return bool(
        cliente.indices.exists(
            index=INDEX_NAME,
        )
    )


def crear_indice(
    recrear: bool = False,
) -> None:
    """
    Crea el índice empresarial.

    Si recrear=True y el índice ya existe,
    lo elimina antes de volver a crearlo.
    """

    cliente = obtener_cliente()

    existe = cliente.indices.exists(
        index=INDEX_NAME,
    )

    if existe and recrear:
        cliente.indices.delete(
            index=INDEX_NAME,
        )

        print(
            f"Índice eliminado: {INDEX_NAME}"
        )

        existe = False

    if existe:
        print(
            f"El índice ya existe: {INDEX_NAME}"
        )
        return

    cliente.indices.create(
        index=INDEX_NAME,
        settings=INDEX_CONFIG["settings"],
        mappings=INDEX_CONFIG["mappings"],
    )

    print(
        f"Índice creado: {INDEX_NAME}"
    )


def convertir_chunk_a_documento(
    chunk,
) -> dict:
    """
    Convierte un KnowledgeChunk al formato
    esperado por Elasticsearch.
    """

    metadata = chunk.metadata or {}

    fecha = metadata.get(
        "fecha",
        None,
    )

    if fecha == "":
        fecha = None

    return {
        "chunk_id": chunk.id,
        "chunk_index": chunk.chunk_index,
        "document_id": chunk.document_id,
        "titulo": chunk.title,
        "contenido": chunk.content,
        "area": metadata.get(
            "area",
            "",
        ),
        "nivel_acceso": int(
            metadata.get(
                "nivel_acceso",
                1,
            )
        ),
        "tipo": metadata.get(
            "tipo",
            "documento",
        ),
        "version": str(
            metadata.get(
                "version",
                "1.0",
            )
        ),
        "estado": metadata.get(
            "estado",
            "vigente",
        ),
        "fecha": fecha,
        "fuente": metadata.get(
            "fuente",
            metadata.get(
                "source",
                "",
            ),
        ),
        "archivo": metadata.get(
            "archivo",
            metadata.get(
                "file_name",
                "",
            ),
        ),
        "ruta_archivo": metadata.get(
            "ruta_archivo",
            metadata.get(
                "archivo",
                "",
            ),
        ),
        "embedding": chunk.embedding,
    }


def diagnosticar_ids_duplicados(
    documentos: list[dict],
) -> None:
    """
    Muestra cuántos chunk_id existen,
    cuántos son únicos y cuáles están duplicados.
    """

    ids = [
        documento["chunk_id"]
        for documento in documentos
    ]

    conteo_ids = Counter(ids)

    duplicados = {
        chunk_id: cantidad
        for chunk_id, cantidad in conteo_ids.items()
        if cantidad > 1
    }

    print(
        f"Chunks generados: {len(ids)}"
    )

    print(
        f"IDs únicos: {len(set(ids))}"
    )

    print(
        f"IDs duplicados: {len(duplicados)}"
    )

    for chunk_id, cantidad in duplicados.items():
        print(
            f"Duplicado: {chunk_id} "
            f"({cantidad} veces)"
        )


def preparar_acciones(
    documentos: list[dict],
):
    """
    Genera las acciones requeridas
    por helpers.bulk().
    """

    for documento in documentos:
        yield {
            "_op_type": "index",
            "_index": INDEX_NAME,
            "_id": documento["chunk_id"],
            "_source": documento,
        }


def validar_documentos(
    documentos: list[dict],
) -> list[dict]:
    """
    Filtra los documentos que cumplen
    los requisitos mínimos de indexación.
    """

    validos = []

    for documento in documentos:
        embedding = documento.get(
            "embedding"
        )

        es_valido = (
            documento.get("chunk_id")
            and documento.get("document_id")
            and documento.get(
                "contenido",
                "",
            ).strip()
            and embedding is not None
            and len(embedding) == 768
        )

        if es_valido:
            validos.append(documento)

    return validos


def indexar_documentos(
    recrear_indice: bool = True,
) -> int:
    """
    Genera chunks mediante el pipeline RAG
    y los indexa en Elasticsearch.

    Por defecto recrea el índice para evitar
    conservar documentos de ejecuciones anteriores.
    """

    cliente = obtener_cliente()

    crear_indice(
        recrear=recrear_indice,
    )

    chunks = generar_chunks(
        DATA_PATH
    )

    documentos = [
        convertir_chunk_a_documento(chunk)
        for chunk in chunks
    ]

    print(
        f"Chunks recibidos: {len(documentos)}"
    )

    diagnosticar_ids_duplicados(
        documentos
    )

    validos = validar_documentos(
        documentos
    )

    cantidad_invalidos = (
        len(documentos) - len(validos)
    )

    if cantidad_invalidos:
        print(
            f"Chunks inválidos omitidos: "
            f"{cantidad_invalidos}"
        )

    if not validos:
        print(
            "No hay chunks válidos para indexar."
        )
        return 0

    print(
        f"Chunks válidos para indexar: "
        f"{len(validos)}"
    )

    exitosos, errores = helpers.bulk(
        cliente,
        preparar_acciones(validos),
        refresh="wait_for",
        raise_on_error=False,
        raise_on_exception=False,
    )

    print(
        f"Chunks indexados correctamente: "
        f"{exitosos}"
    )

    if errores:
        print(
            f"Errores de indexación: "
            f"{len(errores)}"
        )

        for error in errores:
            print(error)

    return int(exitosos)


def contar_documentos() -> int:
    """
    Cuenta los chunks presentes en el índice.
    """

    if not indice_existe():
        return 0

    cliente = obtener_cliente()

    respuesta = cliente.count(
        index=INDEX_NAME,
    )

    return int(
        respuesta["count"]
    )


def eliminar_indice() -> None:
    """
    Elimina el índice empresarial si existe.
    """

    cliente = obtener_cliente()

    if not cliente.indices.exists(
        index=INDEX_NAME,
    ):
        print(
            f"El índice no existe: {INDEX_NAME}"
        )
        return

    cliente.indices.delete(
        index=INDEX_NAME,
    )

    print(
        f"Índice eliminado: {INDEX_NAME}"
    )


def main() -> None:
    """
    Ejecuta el proceso completo de indexación.
    """

    print("=" * 60)
    print(
        "INDEXACIÓN DE DOCUMENTOS EMPRESARIALES"
    )
    print("=" * 60)

    total_indexados = indexar_documentos(
        recrear_indice=True,
    )

    print(
        f"\nDocumentos indexados: "
        f"{total_indexados}"
    )

    total_en_indice = contar_documentos()

    print(
        f"Documentos en Elasticsearch: "
        f"{total_en_indice}"
    )

    print(
        "\nProceso de indexación completado."
    )


if __name__ == "__main__":
    main()