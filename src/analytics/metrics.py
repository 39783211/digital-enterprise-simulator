from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path
from statistics import mean
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]
LOG_FILE = BASE_DIR / "data" / "analytics" / "consultas.csv"


def convertir_booleano(valor: str) -> bool:
    """
    Convierte valores del CSV como True, true, 1 o sí en booleanos.
    """
    return str(valor).strip().lower() in {
        "true",
        "1",
        "yes",
        "si",
        "sí",
    }


def cargar_consultas() -> list[dict[str, Any]]:
    """
    Lee todos los registros almacenados en consultas.csv.
    """
    if not LOG_FILE.exists():
        return []

    with LOG_FILE.open(
        mode="r",
        newline="",
        encoding="utf-8-sig",
    ) as archivo:
        reader = csv.DictReader(archivo)
        return list(reader)


def obtener_metricas() -> dict[str, Any]:
    """
    Calcula los principales indicadores de Knowb2 Insights.
    """
    consultas = cargar_consultas()

    if not consultas:
        return {
            "total_consultas": 0,
            "usuarios_activos": 0,
            "consultas_exitosas": 0,
            "tasa_exito": 0,
            "consultas_bloqueadas": 0,
            "consultas_sin_respuesta": 0,
            "tiempo_promedio": 0,
            "score_promedio": 0,
            "documentos_mas_consultados": [],
            "preguntas_frecuentes": [],
            "consultas_por_area": [],
            "bloqueos_por_area": [],
            "usuarios_mas_activos": [],
            "ultimas_consultas": [],
        }

    total_consultas = len(consultas)

    usuarios_activos = len(
        {
            consulta["usuario"]
            for consulta in consultas
            if consulta["usuario"]
        }
    )

    consultas_exitosas = sum(
        convertir_booleano(consulta["respuesta_exitosa"])
        for consulta in consultas
    )

    consultas_bloqueadas = sum(
        not convertir_booleano(consulta["acceso_permitido"])
        for consulta in consultas
    )

    consultas_sin_respuesta = sum(
        not convertir_booleano(consulta["respuesta_exitosa"])
        and convertir_booleano(consulta["acceso_permitido"])
        for consulta in consultas
    )

    tasa_exito = round(
        (consultas_exitosas / total_consultas) * 100,
        1,
    )

    tiempos: list[float] = []
    scores: list[float] = []

    for consulta in consultas:
        try:
            if consulta["tiempo_respuesta"]:
                tiempos.append(
                    float(consulta["tiempo_respuesta"])
                )
        except (ValueError, TypeError):
            pass

        try:
            if consulta["score"]:
                scores.append(float(consulta["score"]))
        except (ValueError, TypeError):
            pass

    tiempo_promedio = round(mean(tiempos), 2) if tiempos else 0
    score_promedio = round(mean(scores), 2) if scores else 0

    conteo_documentos = Counter(
        consulta["documento_consultado"]
        for consulta in consultas
        if consulta["documento_consultado"]
        and convertir_booleano(consulta["acceso_permitido"])
    )

    documentos_mas_consultados = [
        {
            "documento": documento,
            "consultas": cantidad,
        }
        for documento, cantidad
        in conteo_documentos.most_common(5)
    ]

    conteo_preguntas = Counter(
        consulta["pregunta"]
        for consulta in consultas
        if consulta["pregunta"]
    )

    preguntas_frecuentes = [
        {
            "pregunta": pregunta,
            "consultas": cantidad,
        }
        for pregunta, cantidad
        in conteo_preguntas.most_common(5)
    ]

    conteo_areas = Counter(
        consulta["area_usuario"]
        for consulta in consultas
        if consulta["area_usuario"]
    )

    consultas_por_area = [
        {
            "area": area,
            "consultas": cantidad,
        }
        for area, cantidad
        in conteo_areas.most_common()
    ]

    conteo_bloqueos = Counter(
        consulta["area_documento"]
        for consulta in consultas
        if not convertir_booleano(
            consulta["acceso_permitido"]
        )
        and consulta["area_documento"]
    )

    bloqueos_por_area = [
        {
            "area": area,
            "bloqueos": cantidad,
        }
        for area, cantidad
        in conteo_bloqueos.most_common()
    ]

    conteo_usuarios = Counter(
        consulta["usuario"]
        for consulta in consultas
        if consulta["usuario"]
    )

    usuarios_mas_activos = [
        {
            "usuario": usuario,
            "consultas": cantidad,
        }
        for usuario, cantidad
        in conteo_usuarios.most_common(5)
    ]

    ultimas_consultas = consultas[-5:][::-1]

    return {
        "total_consultas": total_consultas,
        "usuarios_activos": usuarios_activos,
        "consultas_exitosas": consultas_exitosas,
        "tasa_exito": tasa_exito,
        "consultas_bloqueadas": consultas_bloqueadas,
        "consultas_sin_respuesta": consultas_sin_respuesta,
        "tiempo_promedio": tiempo_promedio,
        "score_promedio": score_promedio,
        "documentos_mas_consultados":
            documentos_mas_consultados,
        "preguntas_frecuentes":
            preguntas_frecuentes,
        "consultas_por_area":
            consultas_por_area,
        "bloqueos_por_area":
            bloqueos_por_area,
        "usuarios_mas_activos":
            usuarios_mas_activos,
        "ultimas_consultas":
            ultimas_consultas,
    }


if __name__ == "__main__":
    metricas = obtener_metricas()

    print("\n=== KNOWB2 INSIGHTS ===")
    print(
        f"Total consultas: "
        f"{metricas['total_consultas']}"
    )
    print(
        f"Usuarios activos: "
        f"{metricas['usuarios_activos']}"
    )
    print(
        f"Tasa de éxito: "
        f"{metricas['tasa_exito']} %"
    )
    print(
        f"Consultas bloqueadas: "
        f"{metricas['consultas_bloqueadas']}"
    )
    print(
        f"Consultas sin respuesta: "
        f"{metricas['consultas_sin_respuesta']}"
    )
    print(
        f"Tiempo promedio: "
        f"{metricas['tiempo_promedio']} segundos"
    )
    print(
        f"Score promedio: "
        f"{metricas['score_promedio']}"
    )

    print("\nDocumentos más consultados:")

    for item in metricas["documentos_mas_consultados"]:
        print(
            f"- {item['documento']}: "
            f"{item['consultas']} consultas"
        )

    print("\nConsultas por área:")

    for item in metricas["consultas_por_area"]:
        print(
            f"- {item['area']}: "
            f"{item['consultas']} consultas"
        )

    print("\nBloqueos por área:")

    for item in metricas["bloqueos_por_area"]:
        print(
            f"- {item['area']}: "
            f"{item['bloqueos']} bloqueos"
        )