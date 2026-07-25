"""
Orquestación del flujo RAG completo.

Flujo:
1. Ejecuta retrieval híbrido.
2. Aplica RBAC mediante el retriever.
3. Construye el contexto autorizado.
4. Genera la respuesta con el LLM.
5. Devuelve la respuesta y las fuentes utilizadas.
"""

from typing import Any

from src.retrieval.context_builder import (
    build_messages,
    build_sources,
)
from src.retrieval.llm_client import generar_respuesta
from src.retrieval.retriever import hybrid_search


SIN_RESULTADOS = (
    "No encontré información autorizada para responder tu pregunta. "
    "Puede que el contenido no exista o que tu rol no tenga acceso a él."
)

ERROR_GENERACION = (
    "Encontré información autorizada, pero no fue posible generar "
    "la respuesta en este momento."
)


def responder(
    question: str,
    user_id: str,
    top_k: int = 5,
) -> dict[str, Any]:
    """
    Responde una pregunta utilizando únicamente chunks autorizados por RBAC.

    Si no existen resultados autorizados, no llama al LLM.
    """

    pregunta = question.strip()
    usuario = user_id.strip()

    if not pregunta:
        raise ValueError(
            "La pregunta no puede estar vacía."
        )

    if not usuario:
        raise ValueError(
            "El identificador del usuario no puede estar vacío."
        )

    if top_k < 1:
        raise ValueError(
            "top_k debe ser mayor o igual a 1."
        )

    chunks = hybrid_search(
        pregunta,
        usuario,
        top_k=top_k,
    )

    if not chunks:
        return {
            "respuesta": SIN_RESULTADOS,
            "fuentes": [],
        }

    messages = build_messages(
        pregunta,
        chunks,
    )

    fuentes = build_sources(
        chunks,
    )

    try:
        respuesta = generar_respuesta(
            messages,
        )
    except Exception as error:
        return {
            "respuesta": ERROR_GENERACION,
            "fuentes": fuentes,
            "error": str(error),
        }

    if not respuesta:
        return {
            "respuesta": ERROR_GENERACION,
            "fuentes": fuentes,
        }

    return {
        "respuesta": respuesta,
        "fuentes": fuentes,
    }