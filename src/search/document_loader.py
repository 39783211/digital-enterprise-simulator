"""
Carga todos los documentos del Digital Enterprise Simulator.

Lee documentos Markdown (.md) y sus archivos
.metadata.json desde SharePoint e Intranet.

Devuelve una lista uniforme de documentos para
ser indexados posteriormente en Elasticsearch.
"""

from pathlib import Path
import json


BASE_DIR = Path(__file__).resolve().parents[2]

SHAREPOINT_DIR = BASE_DIR / "data" / "sharepoint"
INTRANET_DIR = BASE_DIR / "data" / "intranet"


CAMPOS_OBLIGATORIOS = {
    "document_id",
    "titulo",
    "area",
    "nivel_acceso",
    "tipo",
    "version",
    "estado",
    "fecha",
    "fuente",
    "contenido",
}


def obtener_documentos_markdown(carpeta: Path) -> list[Path]:
    """
    Devuelve todos los archivos .md contenidos
    dentro de una carpeta y sus subcarpetas.
    """

    if not carpeta.exists():
        return []

    return list(carpeta.rglob("*.md"))


def leer_markdown(ruta_md: Path) -> str:
    """
    Lee el contenido de un archivo Markdown.
    """

    if not ruta_md.exists():
        raise FileNotFoundError(
            f"No se encontró el documento: {ruta_md}"
        )

    return ruta_md.read_text(
        encoding="utf-8-sig"
    ).strip()


def obtener_ruta_metadata(ruta_md: Path) -> Path:
    """
    Construye la ruta del archivo de metadata
    asociado a un documento Markdown.

    Ejemplo:

    politica_descuentos.md
    politica_descuentos.metadata.json
    """

    return ruta_md.with_name(
        f"{ruta_md.stem}.metadata.json"
    )


def leer_metadata(ruta_md: Path) -> dict:
    """
    Lee el archivo de metadata asociado
    a un documento Markdown.
    """

    ruta_metadata = obtener_ruta_metadata(ruta_md)

    if not ruta_metadata.exists():
        raise FileNotFoundError(
            f"No se encontró metadata para: {ruta_md.name}"
        )

    with ruta_metadata.open(
        mode="r",
        encoding="utf-8-sig",
    ) as archivo:
        metadata = json.load(archivo)

    return metadata


def cargar_documento(ruta_md: Path) -> dict:
    """
    Combina el contenido Markdown y su metadata
    en un único diccionario.
    """

    metadata = leer_metadata(ruta_md)
    contenido = leer_markdown(ruta_md)

    documento = {
        **metadata,
        "contenido": contenido,
        "ruta_archivo": str(
            ruta_md.relative_to(BASE_DIR)
        ),
    }

    return documento


def cargar_documentos_desde(
    carpeta: Path,
) -> list[dict]:
    """
    Carga todos los documentos válidos
    encontrados dentro de una carpeta.
    """

    documentos = []
    rutas_md = obtener_documentos_markdown(carpeta)

    for ruta_md in rutas_md:
        try:
            documento = cargar_documento(ruta_md)
            documentos.append(documento)

        except (
            FileNotFoundError,
            json.JSONDecodeError,
            UnicodeDecodeError,
        ) as error:
            print(
                f"Documento omitido: {ruta_md.name}. "
                f"Motivo: {error}"
            )

    return documentos


def cargar_todos_los_documentos() -> list[dict]:
    """
    Carga todos los documentos de SharePoint
    e Intranet.
    """

    documentos = []

    documentos.extend(
        cargar_documentos_desde(SHAREPOINT_DIR)
    )

    documentos.extend(
        cargar_documentos_desde(INTRANET_DIR)
    )

    return documentos


def validar_documento(
    documento: dict,
) -> list[str]:
    """
    Valida que un documento tenga los campos
    y valores mínimos necesarios para indexarse.
    """

    errores = []

    campos_faltantes = (
        CAMPOS_OBLIGATORIOS - documento.keys()
    )

    if campos_faltantes:
        errores.append(
            "Faltan campos: "
            + ", ".join(
                sorted(campos_faltantes)
            )
        )

    document_id = str(
        documento.get("document_id", "")
    ).strip()

    if not document_id:
        errores.append("document_id vacío.")

    titulo = str(
        documento.get("titulo", "")
    ).strip()

    if not titulo:
        errores.append("titulo vacío.")

    area = str(
        documento.get("area", "")
    ).strip()

    if not area:
        errores.append("area vacía.")

    try:
        nivel_acceso = int(
            documento.get("nivel_acceso", 0)
        )

        if nivel_acceso not in {
            1,
            2,
            3,
            4,
            5,
        }:
            errores.append(
                "nivel_acceso debe estar entre 1 y 5."
            )

    except (TypeError, ValueError):
        errores.append(
            "nivel_acceso debe ser un número entero."
        )

    estado = str(
        documento.get("estado", "")
    ).lower()

    if estado not in {
        "vigente",
        "borrador",
        "archivado",
    }:
        errores.append(
            "estado no reconocido."
        )

    contenido = str(
        documento.get("contenido", "")
    ).strip()

    if not contenido:
        errores.append("contenido vacío.")

    return errores


def validar_coleccion_documentos(
    documentos: list[dict],
) -> tuple[list[dict], list[dict]]:
    """
    Separa documentos válidos e inválidos
    y detecta document_id duplicados.
    """

    validos = []
    invalidos = []
    ids_encontrados = set()

    for documento in documentos:
        errores = validar_documento(documento)

        document_id = str(
            documento.get("document_id", "")
        ).strip()

        if document_id in ids_encontrados:
            errores.append(
                f"document_id duplicado: {document_id}"
            )

        elif document_id:
            ids_encontrados.add(document_id)

        if errores:
            invalidos.append(
                {
                    "document_id": document_id,
                    "titulo": documento.get(
                        "titulo",
                        "Sin título",
                    ),
                    "errores": errores,
                }
            )

        else:
            validos.append(documento)

    return validos, invalidos


if __name__ == "__main__":
    documentos = cargar_todos_los_documentos()

    validos, invalidos = (
        validar_coleccion_documentos(
            documentos
        )
    )

    print("=" * 60)
    print("VALIDACIÓN DE DOCUMENTOS")
    print("=" * 60)

    print(
        f"\nDocumentos cargados: "
        f"{len(documentos)}"
    )

    print(
        f"Documentos válidos: "
        f"{len(validos)}"
    )

    print(
        f"Documentos inválidos: "
        f"{len(invalidos)}"
    )

    if invalidos:
        print("\nErrores encontrados:")

        for documento in invalidos:
            print(
                f"\n{documento['document_id']} - "
                f"{documento['titulo']}"
            )

            for error in documento["errores"]:
                print(f"  - {error}")

    else:
        print(
            "\nTodos los documentos están "
            "listos para Elasticsearch."
        )

    if validos:
        print("\nPrimer documento válido:")

        print(
            json.dumps(
                validos[0],
                indent=2,
                ensure_ascii=False,
            )
        )