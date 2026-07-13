"""
Registro de auditoría para accesos permitidos y denegados.
"""

from csv import DictWriter
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
LOGS_DIR = BASE_DIR / "data" / "logs"
AUDIT_PATH = LOGS_DIR / "accesos_rbac.csv"

COLUMNAS = [
    "fecha_hora",
    "usuario",
    "documento",
    "area",
    "accion",
    "resultado",
    "motivo",
]


def registrar_acceso(
    usuario: str,
    documento: dict[str, object],
    accion: str,
    permitido: bool,
    motivo: str,
) -> None:
    """Registra un intento de acceso en un archivo CSV."""

    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    archivo_existe = AUDIT_PATH.exists()

    registro = {
        "fecha_hora": datetime.now().isoformat(timespec="seconds"),
        "usuario": usuario,
        "documento": documento.get("titulo", "Sin título"),
        "area": documento.get("area", "Sin área"),
        "accion": accion,
        "resultado": "PERMITIDO" if permitido else "DENEGADO",
        "motivo": motivo,
    }

    with AUDIT_PATH.open(
        mode="a",
        encoding="utf-8-sig",
        newline="",
    ) as archivo:
        escritor = DictWriter(
            archivo,
            fieldnames=COLUMNAS,
        )

        if not archivo_existe:
            escritor.writeheader()

        escritor.writerow(registro)
        