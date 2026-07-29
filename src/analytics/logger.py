from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Optional


BASE_DIR = Path(__file__).resolve().parents[2]
ANALYTICS_DIR = BASE_DIR / "data" / "analytics"
LOG_FILE = ANALYTICS_DIR / "consultas.csv"

CAMPOS = [
    "fecha_hora",
    "usuario",
    "rol",
    "area_usuario",
    "pregunta",
    "documento_consultado",
    "area_documento",
    "score",
    "acceso_permitido",
    "motivo_bloqueo",
    "respuesta_exitosa",
    "tiempo_respuesta",
    "modelo_llm",
]


def inicializar_archivo() -> None:
    """
    Crea la carpeta de analítica y el archivo CSV con encabezados
    cuando todavía no existen.
    """
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)

    if not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0:
        with LOG_FILE.open(
            mode="w",
            newline="",
            encoding="utf-8-sig",
        ) as archivo:
            writer = csv.DictWriter(
                archivo,
                fieldnames=CAMPOS,
            )
            writer.writeheader()


def registrar_consulta(
    usuario: str,
    pregunta: str,
    rol: str = "",
    area_usuario: str = "",
    documento_consultado: str = "",
    area_documento: str = "",
    score: Optional[float] = None,
    acceso_permitido: bool = True,
    motivo_bloqueo: str = "",
    respuesta_exitosa: bool = True,
    tiempo_respuesta: Optional[float] = None,
    modelo_llm: str = "",
) -> None:
    """
    Guarda una consulta realizada por un usuario en consultas.csv.
    """
    inicializar_archivo()

    registro = {
        "fecha_hora": datetime.now().isoformat(timespec="seconds"),
        "usuario": usuario,
        "rol": rol,
        "area_usuario": area_usuario,
        "pregunta": pregunta,
        "documento_consultado": documento_consultado,
        "area_documento": area_documento,
        "score": score if score is not None else "",
        "acceso_permitido": acceso_permitido,
        "motivo_bloqueo": motivo_bloqueo,
        "respuesta_exitosa": respuesta_exitosa,
        "tiempo_respuesta": (
            tiempo_respuesta
            if tiempo_respuesta is not None
            else ""
        ),
        "modelo_llm": modelo_llm,
    }

    with LOG_FILE.open(
        mode="a",
        newline="",
        encoding="utf-8-sig",
    ) as archivo:
        writer = csv.DictWriter(
            archivo,
            fieldnames=CAMPOS,
        )
        writer.writerow(registro)


if __name__ == "__main__":
    registrar_consulta(
        usuario="carlos.rojas@novatel.com",
        rol="Comercial",
        area_usuario="Comercial",
        pregunta="¿Qué descuentos están permitidos para clientes?",
        documento_consultado="Política de descuentos comerciales",
        area_documento="Comercial",
        score=8.10,
        acceso_permitido=True,
        respuesta_exitosa=True,
        tiempo_respuesta=1.8,
        modelo_llm="OpenAI",
    )

    print(f"Consulta registrada correctamente en:\n{LOG_FILE}")