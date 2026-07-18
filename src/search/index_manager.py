"""
Gestión del índice empresarial en Elasticsearch.

Este módulo:
- crea el índice;
- define el mapping;
- carga y valida los documentos;
- indexa los documentos en bloque;
- permite contar y eliminar el índice.
"""

from elasticsearch import helpers

from src.search.document_loader import (
    cargar_todos_los_documentos,
    validar_coleccion_documentos,
)
from src.search.elastic_client import obtener_cliente


INDEX_NAME = "enterprise_documents"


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
    """Indica si el índice empresarial ya existe."""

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


def preparar_acciones(
    documentos: list[dict],
):
    """
    Genera las acciones requeridas por helpers.bulk().
    """

    for documento in documentos:
        yield {
            "_op_type": "index",
            "_index": INDEX_NAME,
            "_id": documento["document_id"],
            "_source": documento,
        }


def indexar_documentos() -> int:
    """
    Carga, valida e indexa todos los documentos.
    """

    cliente = obtener_cliente()

    if not indice_existe():
        crear_indice()

    documentos = cargar_todos_los_documentos()

    validos, invalidos = (
        validar_coleccion_documentos(
            documentos
        )
    )

    if invalidos:
        print(
            "\nNo se indexarán documentos inválidos:"
        )

        for documento in invalidos:
            print(
                f"\n{documento['document_id']} - "
                f"{documento['titulo']}"
            )

            for error in documento["errores"]:
                print(f"  - {error}")

        raise ValueError(
            f"Se encontraron "
            f"{len(invalidos)} documentos inválidos."
        )

    if not validos:
        print(
            "No hay documentos válidos para indexar."
        )
        return 0

    exitosos, errores = helpers.bulk(
        cliente,
        preparar_acciones(validos),
        refresh="wait_for",
        raise_on_error=False,
        raise_on_exception=False,
    )

    if errores:
        print(
            f"\nErrores de indexación: "
            f"{len(errores)}"
        )

        for error in errores:
            print(error)

    return exitosos


def contar_documentos() -> int:
    """Cuenta los documentos presentes en el índice."""

    if not indice_existe():
        return 0

    cliente = obtener_cliente()

    respuesta = cliente.count(
        index=INDEX_NAME,
    )

    return int(respuesta["count"])


def eliminar_indice() -> None:
    """Elimina el índice empresarial si existe."""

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


if __name__ == "__main__":
    print("=" * 60)
    print("INDEXACIÓN DE DOCUMENTOS EMPRESARIALES")
    print("=" * 60)

    crear_indice(
        recrear=True,
    )

    total_indexados = indexar_documentos()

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