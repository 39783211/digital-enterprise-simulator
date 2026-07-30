from __future__ import annotations

import csv
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import mean
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]
LOG_FILE = BASE_DIR / "data" / "analytics" / "consultas.csv"


def convertir_booleano(valor: str) -> bool:
    """Convierte valores frecuentes del CSV en booleanos."""

    return str(valor).strip().lower() in {
        "true",
        "1",
        "yes",
        "si",
        "sí",
        "s",
    }


def cargar_consultas() -> list[dict[str, Any]]:
    """Lee todos los registros almacenados en consultas.csv."""

    if not LOG_FILE.exists():
        return []

    with LOG_FILE.open(
        mode="r",
        newline="",
        encoding="utf-8-sig",
    ) as archivo:
        reader = csv.DictReader(archivo)
        return list(reader)


def convertir_fecha(valor: str) -> datetime | None:
    """Convierte una fecha ISO del CSV en datetime."""

    if not valor:
        return None

    try:
        return datetime.fromisoformat(valor.strip())
    except ValueError:
        return None


def obtener_metricas() -> dict[str, Any]:
    """Calcula los principales indicadores de Knowb2 Insights."""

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
            "consultas_por_dia": [],
            "consultas_por_hora": [],
            "consultas_por_modelo": [],
            "ultimas_consultas": [],
        }

    total_consultas = len(consultas)

    usuarios_activos = len(
        {
            consulta.get("usuario", "")
            for consulta in consultas
            if consulta.get("usuario")
        }
    )

    consultas_exitosas = sum(
        convertir_booleano(consulta.get("respuesta_exitosa", ""))
        for consulta in consultas
    )

    consultas_bloqueadas = sum(
        not convertir_booleano(consulta.get("acceso_permitido", ""))
        for consulta in consultas
    )

    consultas_sin_respuesta = sum(
        not convertir_booleano(consulta.get("respuesta_exitosa", ""))
        and convertir_booleano(consulta.get("acceso_permitido", ""))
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
            tiempo = consulta.get("tiempo_respuesta", "")
            if tiempo:
                tiempos.append(float(tiempo))
        except (ValueError, TypeError):
            pass

        try:
            score = consulta.get("score", "")
            if score:
                scores.append(float(score))
        except (ValueError, TypeError):
            pass

    tiempo_promedio = round(mean(tiempos), 2) if tiempos else 0
    score_promedio = round(mean(scores), 2) if scores else 0

    conteo_documentos = Counter(
        consulta.get("documento_consultado", "")
        for consulta in consultas
        if consulta.get("documento_consultado")
        and convertir_booleano(
            consulta.get("acceso_permitido", "")
        )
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
        consulta.get("pregunta", "")
        for consulta in consultas
        if consulta.get("pregunta")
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
        consulta.get("area_usuario", "")
        for consulta in consultas
        if consulta.get("area_usuario")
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
        consulta.get("area_documento", "")
        for consulta in consultas
        if not convertir_booleano(
            consulta.get("acceso_permitido", "")
        )
        and consulta.get("area_documento")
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
        consulta.get("usuario", "")
        for consulta in consultas
        if consulta.get("usuario")
    )

    usuarios_mas_activos = [
        {
            "usuario": usuario,
            "consultas": cantidad,
        }
        for usuario, cantidad
        in conteo_usuarios.most_common(5)
    ]

    conteo_dias: Counter[str] = Counter()
    conteo_horas: Counter[int] = Counter()

    for consulta in consultas:
        fecha = convertir_fecha(
            consulta.get("fecha_hora", "")
        )

        if fecha is None:
            continue

        conteo_dias[fecha.date().isoformat()] += 1
        conteo_horas[fecha.hour] += 1

    consultas_por_dia = [
        {
            "fecha": fecha,
            "consultas": conteo_dias[fecha],
        }
        for fecha in sorted(conteo_dias)
    ]

    consultas_por_hora = [
        {
            "hora": f"{hora:02d}:00",
            "consultas": conteo_horas[hora],
        }
        for hora in sorted(conteo_horas)
    ]

    conteo_modelos = Counter(
        consulta.get("modelo_llm", "")
        for consulta in consultas
        if consulta.get("modelo_llm")
    )

    consultas_por_modelo = [
        {
            "modelo": modelo,
            "consultas": cantidad,
        }
        for modelo, cantidad
        in conteo_modelos.most_common()
    ]

    consultas_ordenadas = sorted(
        consultas,
        key=lambda consulta: (
            convertir_fecha(
                consulta.get("fecha_hora", "")
            )
            or datetime.min
        ),
    )

    ultimas_consultas = consultas_ordenadas[-5:][::-1]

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
        "consultas_por_dia":
            consultas_por_dia,
        "consultas_por_hora":
            consultas_por_hora,
        "consultas_por_modelo":
            consultas_por_modelo,
        "ultimas_consultas":
            ultimas_consultas,
    }


if __name__ == "__main__":
    from pprint import pprint

    pprint(obtener_metricas())