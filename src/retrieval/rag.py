"""Orquesta el RAG completo: retrieval híbrido + RBAC -> contexto -> LLM."""

from src.retrieval.context_builder import build_messages, build_sources
from src.retrieval.llm_client import generar_respuesta
from src.retrieval.retriever import hybrid_search

SIN_RESULTADOS = (
    "No encontré información autorizada para responder tu pregunta. "
    "Puede que el contenido no exista o que tu rol no tenga acceso a él."
)


def responder(question: str, user_id: str, top_k: int = 5) -> dict[str, object]:
    """Responde una pregunta usando solo los chunks autorizados por RBAC.

    Si no hay chunks autorizados, no se llama al LLM (evita alucinar y gastar
    tokens sobre un contexto vacío).
    """
    chunks = hybrid_search(question, user_id, top_k=top_k)

    if not chunks:
        return {"respuesta": SIN_RESULTADOS, "fuentes": []}

    messages = build_messages(question, chunks)
    respuesta = generar_respuesta(messages)

    return {"respuesta": respuesta, "fuentes": build_sources(chunks)}
