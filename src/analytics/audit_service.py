from __future__ import annotations

from datetime import datetime
from typing import Any

from src.analytics.metrics import (
    cargar_consultas,
    convertir_booleano,
)


def convertir_numero(
    valor: Any,
    valor_por_defecto: float = 0,
) -> float:
    """Convierte valores numéricos del CSV de forma segura."""

    try:
        if valor in (None, ""):
            return valor_por_defecto

        return float(valor)
    except (TypeError, ValueError):
        return valor_por_defecto


def normalizar_consulta(
    consulta: dict[str, Any],
) -> dict[str, Any]:
    """Transforma una fila del CSV en un registro de auditoría."""

    return {
        "fecha_hora": consulta.get("fecha_hora", ""),
        "usuario": consulta.get("usuario", ""),
        "rol": consulta.get("rol", ""),
        "area_usuario": consulta.get("area_usuario", ""),
        "pregunta": consulta.get("pregunta", ""),
        "documento_consultado": consulta.get(
            "documento_consultado",
            "",
        ),
        "area_documento": consulta.get("area_documento", ""),
        "score": convertir_numero(
            consulta.get("score"),
        ),
        "acceso_permitido": convertir_booleano(
            consulta.get("acceso_permitido", ""),
        ),
        "motivo_bloqueo": consulta.get(
            "motivo_bloqueo",
            "",
        ),
        "respuesta_exitosa": convertir_booleano(
            consulta.get("respuesta_exitosa", ""),
        ),
        "tiempo_respuesta": convertir_numero(
            consulta.get("tiempo_respuesta"),
        ),
        "modelo_llm": consulta.get("modelo_llm", ""),
    }


def obtener_auditoria() -> dict[str, Any]:
    """Devuelve todos los eventos de auditoría ordenados por fecha."""

    consultas = cargar_consultas()

    registros = [
        normalizar_consulta(consulta)
        for consulta in consultas
    ]

    registros_ordenados = sorted(
        registros,
        key=lambda registro: (
            datetime.fromisoformat(registro["fecha_hora"])
            if registro["fecha_hora"]
            else datetime.min
        ),
        reverse=True,
    )

    total = len(registros_ordenados)

    permitidos = sum(
        registro["acceso_permitido"]
        for registro in registros_ordenados
    )

    bloqueados = total - permitidos

    exitosos = sum(
        registro["respuesta_exitosa"]
        for registro in registros_ordenados
    )

    return {
        "resumen": {
            "total_eventos": total,
            "accesos_permitidos": permitidos,
            "accesos_bloqueados": bloqueados,
            "respuestas_exitosas": exitosos,
        },
        "registros": registros_ordenados,
    }


if __name__ == "__main__":
    from pprint import pprint

    pprint(obtener_auditoria())