"""
Orquestación del flujo RAG completo.

Flujo:
1. Ejecuta retrieval híbrido.
2. Aplica RBAC mediante el retriever.
3. Construye el contexto autorizado.
4. Genera la respuesta con el LLM.
5. Registra la consulta para Knowb2 Insights.
6. Devuelve la respuesta y las fuentes utilizadas.
"""

from __future__ import annotations

from time import perf_counter
from typing import Any

from src.analytics.logger import registrar_consulta
from src.retrieval.context_builder import (
    build_messages,
    build_sources,
)
from src.retrieval.llm_client import generar_respuesta
from src.retrieval.retriever import hybrid_search
from src.security.rbac import buscar_usuario


SIN_RESULTADOS = (
    "No encontré información autorizada para responder tu pregunta. "
    "Puede que el contenido no exista o que tu rol no tenga acceso a él."
)

ERROR_GENERACION = (
    "Encontré información autorizada, pero no fue posible generar "
    "la respuesta en este momento."
)


def _obtener_valor(
    elemento: Any,
    posibles_campos: tuple[str, ...],
    valor_defecto: Any = "",
) -> Any:
    """
    Busca un valor dentro de un diccionario usando varios nombres posibles.
    """

    if not isinstance(elemento, dict):
        return valor_defecto

    for campo in posibles_campos:
        valor = elemento.get(campo)

        if valor not in (None, ""):
            return valor

    return valor_defecto


def _extraer_datos_fuente(
    fuentes: list[dict[str, Any]],
) -> tuple[str, str, float | None]:
    """
    Extrae documento, área y score de la primera fuente utilizada.
    """

    if not fuentes:
        return "", "", None

    primera_fuente = fuentes[0]

    documento = _obtener_valor(
        primera_fuente,
        (
            "titulo",
            "title",
            "documento",
            "nombre",
            "archivo",
            "source",
        ),
    )

    area_documento = _obtener_valor(
        primera_fuente,
        (
            "area",
            "area_documento",
            "departamento",
        ),
    )

    score_original = _obtener_valor(
        primera_fuente,
        (
            "score",
            "_score",
            "relevance_score",
        ),
        None,
    )

    try:
        score = (
            float(score_original)
            if score_original not in (None, "")
            else None
        )
    except (TypeError, ValueError):
        score = None

    return (
        str(documento),
        str(area_documento),
        score,
    )


def _registrar_sin_interrumpir(
    **datos: Any,
) -> None:
    """
    Registra la consulta sin permitir que un error de analítica
    interrumpa la respuesta principal del RAG.
    """

    try:
        registrar_consulta(**datos)
    except Exception as error:
        print(
            "Advertencia: no fue posible registrar la consulta "
            f"en Knowb2 Insights: {error}"
        )


def responder(
    question: str,
    user_id: str,
    top_k: int = 5,
) -> dict[str, Any]:
    """
    Responde una pregunta utilizando únicamente chunks autorizados por RBAC.

    Si no existen resultados autorizados, no llama al LLM.
    Cada interacción se registra para Knowb2 Insights.
    """

    inicio = perf_counter()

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

    datos_usuario = buscar_usuario(usuario) or {}

    rol_usuario = str(
        datos_usuario.get("rol", "")
    )

    area_usuario = str(
        datos_usuario.get(
            "area",
            datos_usuario.get(
                "area_usuario",
                rol_usuario,
            ),
        )
    )

    chunks = hybrid_search(
        pregunta,
        usuario,
        top_k=top_k,
    )

    if not chunks:
        tiempo_respuesta = round(
            perf_counter() - inicio,
            3,
        )

        _registrar_sin_interrumpir(
            usuario=usuario,
            rol=rol_usuario,
            area_usuario=area_usuario,
            pregunta=pregunta,
            documento_consultado="Documento restringido",
            area_documento="Área restringida",
            acceso_permitido=False,
            motivo_bloqueo=(
                "No se encontraron resultados autorizados. "
                "El documento relevante puede estar restringido por RBAC."
            ),
            respuesta_exitosa=False,
            tiempo_respuesta=tiempo_respuesta,
            modelo_llm="No utilizado",
        )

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

    documento, area_documento, score = (
        _extraer_datos_fuente(fuentes)
    )

    try:
        respuesta = generar_respuesta(
            messages,
        )
    except Exception as error:
        tiempo_respuesta = round(
            perf_counter() - inicio,
            3,
        )

        _registrar_sin_interrumpir(
            usuario=usuario,
            rol=rol_usuario,
            area_usuario=area_usuario,
            pregunta=pregunta,
            documento_consultado=documento,
            area_documento=area_documento,
            score=score,
            acceso_permitido=True,
            motivo_bloqueo="Error al generar la respuesta",
            respuesta_exitosa=False,
            tiempo_respuesta=tiempo_respuesta,
            modelo_llm="OpenAI",
        )

        return {
            "respuesta": ERROR_GENERACION,
            "fuentes": fuentes,
            "error": str(error),
        }

    if not respuesta:
        tiempo_respuesta = round(
            perf_counter() - inicio,
            3,
        )

        _registrar_sin_interrumpir(
            usuario=usuario,
            rol=rol_usuario,
            area_usuario=area_usuario,
            pregunta=pregunta,
            documento_consultado=documento,
            area_documento=area_documento,
            score=score,
            acceso_permitido=True,
            motivo_bloqueo=(
                "El LLM devolvió una respuesta vacía"
            ),
            respuesta_exitosa=False,
            tiempo_respuesta=tiempo_respuesta,
            modelo_llm="OpenAI",
        )

        return {
            "respuesta": ERROR_GENERACION,
            "fuentes": fuentes,
        }

    tiempo_respuesta = round(
        perf_counter() - inicio,
        3,
    )

    _registrar_sin_interrumpir(
        usuario=usuario,
        rol=rol_usuario,
        area_usuario=area_usuario,
        pregunta=pregunta,
        documento_consultado=documento,
        area_documento=area_documento,
        score=score,
        acceso_permitido=True,
        respuesta_exitosa=True,
        tiempo_respuesta=tiempo_respuesta,
        modelo_llm="OpenAI",
    )

    return {
        "respuesta": respuesta,
        "fuentes": fuentes,
    }