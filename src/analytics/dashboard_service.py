"""
Servicio de analítica para Knowb2 Insights.

Prepara la información que será consumida por FastAPI y el frontend.
"""

from typing import Any

from src.analytics.metrics import obtener_metricas


def obtener_dashboard() -> dict[str, Any]:
    """Devuelve todas las métricas listas para el dashboard."""

    metricas = obtener_metricas()

    return {
        "resumen": {
            "total_consultas": metricas["total_consultas"],
            "usuarios_activos": metricas["usuarios_activos"],
            "tasa_exito": metricas["tasa_exito"],
            "consultas_bloqueadas": metricas["consultas_bloqueadas"],
            "consultas_sin_respuesta": metricas["consultas_sin_respuesta"],
            "tiempo_promedio": metricas["tiempo_promedio"],
            "score_promedio": metricas["score_promedio"],
        },
        "documentos_mas_consultados":
            metricas["documentos_mas_consultados"],
        "preguntas_frecuentes":
            metricas["preguntas_frecuentes"],
        "consultas_por_area":
            metricas["consultas_por_area"],
        "bloqueos_por_area":
            metricas["bloqueos_por_area"],
        "usuarios_mas_activos":
            metricas["usuarios_mas_activos"],
        "consultas_por_dia":
            metricas["consultas_por_dia"],
        "consultas_por_hora":
            metricas["consultas_por_hora"],
        "consultas_por_modelo":
            metricas["consultas_por_modelo"],
        "ultimas_consultas":
            metricas["ultimas_consultas"],
    }


if __name__ == "__main__":
    from pprint import pprint

    pprint(obtener_dashboard())