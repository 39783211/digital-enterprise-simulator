"""
Cliente OpenAI para generar respuestas del asistente RAG.

Recibe los mensajes construidos por context_builder.py
y devuelve únicamente la respuesta generada por el modelo.
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL_NAME = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini",
)

_client: OpenAI | None = None


def _obtener_cliente() -> OpenAI:
    """
    Crea el cliente OpenAI una única vez.
    """

    global _client

    if _client is None:

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "No se encontró la variable OPENAI_API_KEY "
                "en el archivo .env."
            )

        _client = OpenAI(
            api_key=api_key,
        )

    return _client


def generar_respuesta(
    messages: list[dict[str, str]],
) -> str:
    """
    Envía el prompt al LLM y devuelve
    únicamente el texto de la respuesta.
    """

    if not messages:
        raise ValueError(
            "La lista de mensajes está vacía."
        )

    respuesta = _obtener_cliente().chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.2,
        max_tokens=800,
    )

    contenido = respuesta.choices[0].message.content

    if contenido is None:
        return ""

    return contenido.strip()
