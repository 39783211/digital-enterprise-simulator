"""
Funciones para cargar usuarios, roles y permisos
desde los archivos CSV del simulador.
"""

from pathlib import Path
import csv


# Ruta raíz del proyecto.
# data_loader.py está en:
# src/security/data_loader.py
#
# parents[0] = security
# parents[1] = src
# parents[2] = raíz del proyecto
BASE_DIR = Path(__file__).resolve().parents[2]

IDENTITY_DIR = BASE_DIR / "data" / "identity"

USUARIOS_PATH = IDENTITY_DIR / "usuarios.csv"
ROLES_PATH = IDENTITY_DIR / "roles.csv"
PERMISOS_PATH = IDENTITY_DIR / "permisos.csv"


def cargar_csv(ruta: Path) -> list[dict[str, str]]:
    """
    Lee un archivo CSV y devuelve una lista de diccionarios.

    Cada fila del CSV se convierte en un diccionario.
    """

    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ruta}"
        )

    with ruta.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as archivo:
        lector = csv.DictReader(archivo)
        datos = list(lector)

    if not datos:
        raise ValueError(
            f"El archivo está vacío: {ruta}"
        )

    return datos


def cargar_usuarios() -> list[dict[str, str]]:
    """Carga los usuarios del simulador."""
    return cargar_csv(USUARIOS_PATH)


def cargar_roles() -> list[dict[str, str]]:
    """Carga los roles del simulador."""
    return cargar_csv(ROLES_PATH)


def cargar_permisos() -> list[dict[str, str]]:
    """Carga la matriz de permisos del simulador."""
    return cargar_csv(PERMISOS_PATH)
