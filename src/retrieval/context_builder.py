"""
Construcción del contexto y de los mensajes enviados al LLM.

Este módulo recibe los chunks autorizados por RBAC, obtenidos mediante
``retriever.hybrid_search()``, y los convierte en:

- un bloque de contexto numerado;
- mensajes con formato de chat;
- una lista resumida de fuentes.

El contexto se limita para evitar repeticiones excesivas y superar
innecesariamente la capacidad del modelo.
"""

from collections import Counter
from typing import Any


SYSTEM_PROMPT = (
    "Eres el asistente interno de NovaTel Enterprise. "
    "Respondes preguntas de empleados usando únicamente la información "
    "contenida en las fuentes numeradas proporcionadas como contexto.\n\n"
    "Reglas obligatorias:\n"
    "1. No uses conocimiento externo.\n"
    "2. No inventes datos ni completes información que no aparezca "
    "en las fuentes.\n"
    "3. Cita cada afirmación relevante utilizando el número de la fuente "
    "entre corchetes, por ejemplo [1].\n"
    "4. Si el contexto no contiene información suficiente para responder, "
    "indícalo explícitamente.\n"
    "5. No menciones ni reveles documentos que no estén incluidos en el "
    "contexto autorizado.\n"
    "6. Responde en español, de manera clara, breve y directa."
)


DEFAULT_MAX_CONTEXT_CHARS = 12_000
DEFAULT_MAX_CHUNKS_PER_DOCUMENT = 2


def _obtener_metadata(
    chunk: dict[str, Any],
) -> dict[str, Any]:
    """
    Obtiene de forma segura los metadatos de un chunk.
    """

    metadata = chunk.get("metadata", {})

    if not isinstance(metadata, dict):
        return {}

    return metadata


def _obtener_contenido(
    chunk: dict[str, Any],
) -> str:
    """
    Obtiene y limpia el contenido textual de un chunk.
    """

    contenido = chunk.get("content", "")

    if contenido is None:
        return ""

    return str(contenido).strip()


def seleccionar_chunks_contexto(
    chunks: list[dict[str, Any]],
    max_chunks_por_documento: int = DEFAULT_MAX_CHUNKS_PER_DOCUMENT,
    max_context_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
) -> list[dict[str, Any]]:
    """
    Selecciona los chunks que se incluirán en el contexto.

    Reglas:
    - conserva el orden entregado por el retriever;
    - elimina chunks sin contenido;
    - elimina chunk_id repetidos;
    - limita la cantidad de chunks por documento;
    - limita el tamaño aproximado del contexto.
    """

    if max_chunks_por_documento < 1:
        raise ValueError(
            "max_chunks_por_documento debe ser mayor o igual a 1."
        )

    if max_context_chars < 1:
        raise ValueError(
            "max_context_chars debe ser mayor o igual a 1."
        )

    seleccionados = []
    chunk_ids_vistos = set()
    documentos_contados = Counter()
    caracteres_acumulados = 0

    for posicion, chunk in enumerate(chunks):
        if not isinstance(chunk, dict):
            continue

        contenido = _obtener_contenido(chunk)

        if not contenido:
            continue

        metadata = _obtener_metadata(chunk)

        chunk_id = (
            chunk.get("chunk_id")
            or metadata.get("chunk_id")
            or f"resultado_{posicion}"
        )

        chunk_id = str(chunk_id)

        if chunk_id in chunk_ids_vistos:
            continue

        document_id = (
            metadata.get("document_id")
            or chunk.get("document_id")
            or chunk_id
        )

        document_id = str(document_id)

        if (
            documentos_contados[document_id]
            >= max_chunks_por_documento
        ):
            continue

        caracteres_estimados = len(contenido)

        if (
            seleccionados
            and caracteres_acumulados + caracteres_estimados
            > max_context_chars
        ):
            break

        seleccionados.append(chunk)
        chunk_ids_vistos.add(chunk_id)
        documentos_contados[document_id] += 1
        caracteres_acumulados += caracteres_estimados

    return seleccionados


def build_context(
    chunks: list[dict[str, Any]],
    max_chunks_por_documento: int = DEFAULT_MAX_CHUNKS_PER_DOCUMENT,
    max_context_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
) -> str:
    """
    Numera los chunks autorizados y construye el bloque de contexto.
    """

    chunks_seleccionados = seleccionar_chunks_contexto(
        chunks=chunks,
        max_chunks_por_documento=max_chunks_por_documento,
        max_context_chars=max_context_chars,
    )

    if not chunks_seleccionados:
        return "No se encontraron fuentes autorizadas con contenido relevante."

    bloques = []

    for indice, chunk in enumerate(
        chunks_seleccionados,
        start=1,
    ):
        metadata = _obtener_metadata(chunk)
        contenido = _obtener_contenido(chunk)

        titulo = metadata.get(
            "titulo",
            "Sin título",
        )

        document_id = metadata.get(
            "document_id",
            chunk.get(
                "document_id",
                "desconocido",
            ),
        )

        area = metadata.get(
            "area",
            "No especificada",
        )

        tipo = metadata.get(
            "tipo",
            "documento",
        )

        archivo = metadata.get(
            "archivo",
            "",
        )

        encabezado = (
            f"[{indice}] {titulo}\n"
            f"Documento: {document_id}\n"
            f"Área: {area}\n"
            f"Tipo: {tipo}"
        )

        if archivo:
            encabezado += f"\nArchivo: {archivo}"

        bloques.append(
            f"{encabezado}\n"
            f"Contenido:\n{contenido}"
        )

    return "\n\n---\n\n".join(bloques)


def build_messages(
    question: str,
    chunks: list[dict[str, Any]],
    max_chunks_por_documento: int = DEFAULT_MAX_CHUNKS_PER_DOCUMENT,
    max_context_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
) -> list[dict[str, str]]:
    """
    Construye los mensajes de chat enviados al LLM.
    """

    pregunta = question.strip()

    if not pregunta:
        raise ValueError(
            "La pregunta no puede estar vacía."
        )

    contexto = build_context(
        chunks=chunks,
        max_chunks_por_documento=max_chunks_por_documento,
        max_context_chars=max_context_chars,
    )

    mensaje_usuario = (
        "Fuentes autorizadas:\n\n"
        f"{contexto}\n\n"
        "Pregunta del empleado:\n"
        f"{pregunta}\n\n"
        "Responde únicamente con base en las fuentes autorizadas."
    )

    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": mensaje_usuario,
        },
    ]


def build_sources(
    chunks: list[dict[str, Any]],
    max_chunks_por_documento: int = DEFAULT_MAX_CHUNKS_PER_DOCUMENT,
    max_context_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
) -> list[dict[str, Any]]:
    """
    Resume las fuentes incluidas en el contexto.

    La numeración coincide con la utilizada por ``build_context``.
    """

    chunks_seleccionados = seleccionar_chunks_contexto(
        chunks=chunks,
        max_chunks_por_documento=max_chunks_por_documento,
        max_context_chars=max_context_chars,
    )

    fuentes = []

    for indice, chunk in enumerate(
        chunks_seleccionados,
        start=1,
    ):
        metadata = _obtener_metadata(chunk)

        fuentes.append(
            {
                "numero": indice,
                "titulo": metadata.get(
                    "titulo",
                    "Sin título",
                ),
                "document_id": metadata.get(
                    "document_id",
                    chunk.get(
                        "document_id",
                        "",
                    ),
                ),
                "area": metadata.get(
                    "area",
                    "",
                ),
                "tipo": metadata.get(
                    "tipo",
                    "",
                ),
                "archivo": metadata.get(
                    "archivo",
                    "",
                ),
                "chunk_id": (
                    chunk.get("chunk_id")
                    or metadata.get("chunk_id")
                    or ""
                ),
            }
        )

    return fuentes