"""Armado del contexto y del prompt que se envía al LLM.

Toma los chunks ya autorizados por RBAC (salida de ``retriever.hybrid_search``)
y los convierte en el bloque de contexto + los mensajes de chat que espera la
API de OpenAI.
"""

SYSTEM_PROMPT = (
    "Eres el asistente interno de Novatel. Respondes preguntas de empleados "
    "usando ÚNICAMENTE la información de las fuentes numeradas que se te dan "
    "como contexto; nunca uses conocimiento externo ni inventes datos.\n"
    "- Cita la fuente de cada afirmación con su número entre corchetes, ej. [1].\n"
    "- Si el contexto no contiene la respuesta, dilo explícitamente en vez de "
    "adivinar.\n"
    "- Responde en español, de forma breve y directa."
)


def build_context(chunks: list[dict[str, object]]) -> str:
    """Numera los chunks autorizados y arma el bloque de contexto para el prompt."""
    bloques = []
    for indice, chunk in enumerate(chunks, start=1):
        metadata = chunk["metadata"]
        encabezado = f"[{indice}] {metadata.get('titulo', 'Sin título')} (documento: {metadata.get('document_id', '?')}, área: {metadata.get('area', '?')})"
        bloques.append(f"{encabezado}\n{chunk['content']}")
    return "\n\n".join(bloques)


def build_messages(question: str, chunks: list[dict[str, object]]) -> list[dict[str, str]]:
    """Arma los mensajes de chat (system + user con contexto y pregunta)."""
    contexto = build_context(chunks)
    mensaje_usuario = f"Contexto:\n{contexto}\n\nPregunta: {question}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": mensaje_usuario},
    ]


def build_sources(chunks: list[dict[str, object]]) -> list[dict[str, object]]:
    """Resume las fuentes usadas, en el mismo orden numerado que el contexto."""
    return [
        {
            "numero": indice,
            "titulo": chunk["metadata"].get("titulo"),
            "document_id": chunk["metadata"].get("document_id"),
            "area": chunk["metadata"].get("area"),
        }
        for indice, chunk in enumerate(chunks, start=1)
    ]
