from pathlib import Path
import csv

from src.rag.loaders.base_loader import BaseLoader
from src.domains.models.knowledge_document import KnowledgeDocument

CSV_EXCLUIDOS = {
    "respuestas_esperadas.csv",
    "preguntas.csv",
    "preguntas_prueba.csv",
    "evaluacion.csv",
    "documentos_index.csv",
    "accesos_rbac.csv",
}

class Csv_loader(BaseLoader):
    """
    Loader encargado de cargar documentos almacenados en archivos CSV.

    Cada fila del CSV se transforma en un KnowledgeDocument independiente.
    """

    def __init__(self, path: Path):
        super().__init__(path)

    def load(self):
        """
        Carga todos los archivos CSV de la carpeta indicada.
        """
        documents = []

        csv_files = self._get_csv_files()

        for file_path in csv_files:
            documents.extend(
                self._load_csv(file_path)
            )

        return documents

    def _get_csv_files(self):
        """
        Obtiene todos los archivos CSV excepto
        los utilizados para evaluación.
        """

        archivos = []

        for archivo in self._path.rglob("*.csv"):

            if archivo.name.lower() in CSV_EXCLUIDOS:
                print(
                    f"CSV omitido: {archivo.name}"
                )
                continue

            archivos.append(archivo)

        return archivos

    def _load_csv(self, file_path: Path):
        """
        Convierte todas las filas de un archivo CSV en documentos.
        """
        documents = []
        rows = self._read_csv(file_path)

        for row_index, row in enumerate(rows):
            content = self._row_to_text(row)

            id_key = next(
                (
                    key
                    for key in row
                    if key.endswith("_id")
                ),
                None,
            )

            base_id = (
                row.get(id_key)
                if id_key and row.get(id_key)
                else str(row_index)
            )

            document_id = (
                f"{file_path.stem}_{base_id}"
            )

            title = row.get(
                "nombre",
                row.get(
                    "descripcion",
                    str(document_id),
                ),
            )

            metadata = {
                "source": file_path.stem,
                "file_name": file_path.name,
                "row_index": row_index,
            }

            documents.append(
                KnowledgeDocument(
                    id=str(document_id),
                    title=str(title),
                    content=content,
                    metadata=metadata,
                )
            )

        return documents

    def _read_csv(self, file_path: Path):
        """
        Lee un CSV y devuelve sus filas como diccionarios.
        """
        with file_path.open(
            mode="r",
            encoding="utf-8-sig",
            newline="",
        ) as csv_file:
            reader = csv.DictReader(csv_file)
            return list(reader)

    def _row_to_text(self, row):
        """
        Convierte una fila del CSV en texto estructurado.
        """
        lines = []

        for key, value in row.items():
            readable_key = key.replace(
                "_",
                " ",
            ).capitalize()

            lines.append(
                f"{readable_key}: {value}"
            )

        return "\n".join(lines)