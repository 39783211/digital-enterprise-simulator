"""Envío del prompt (contexto + pregunta) al LLM que redacta la respuesta final."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

_client: OpenAI | None = None


def _obtener_cliente() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI()
    return _client


def generar_respuesta(messages: list[dict[str, str]]) -> str:
    """Envía los mensajes (system + contexto/pregunta) al LLM y devuelve el texto de la respuesta."""
    respuesta = _obtener_cliente().chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.2,
    )
    return respuesta.choices[0].message.content
