from pathlib import Path
import csv

from domains.models.knowledge_document import KnowledgeDocument
from loaders.base_loader import  BaseLoader

class Csv_loader(BaseLoader):
    '''
    Loader encargado de cargar documentos almacenados en archivos CSV.

    Cada fila del CSV se transforma en un KnowledgeDocument independiente,
    permitiendo que el sistema RAG recupere información con mayor precisión.
    '''
    def __init__(self, path):
        '''
        Inicializa el loader indicando la carpeta que contiene
        los archivos CSV.
        '''
        super().__init__(path)

    def load(self):
        '''
        Carga todos los archivos CSV de la carpeta indicada.
        '''
        documents = []

        csv_files = self._get_csv_files()

        for file_path in csv_files:
            documents.extend(
                self._load_csv(file_path)
        )

        return documents

    def _load_csv(self, file_path):
        '''
        Convierte todas las filas de un archivo CSV en documentos.
        '''
        documents = []

        rows = self._read_csv(file_path)

        for row in rows:

            content = self._convert_row_to_text(row)

            id_key = next(
            (key for key in row if key.endswith("_id")),
            None
            )

        document_id = row.get(id_key, file_path.stem)

        title = row.get(
            "nombre",
            row.get("descripcion", document_id)
        )

        metadata = {
            "source": file_path.stem
        }

        documents.append(
            KnowledgeDocument(
                id=document_id,
                title=title,
                content=content,
                metadata=metadata,
            )
        )

        return documents
    
    def _read_csv(self, file_path):
        '''
        Lee un archivo CSV y devuelve sus filas como una lista de diccionarios.
        '''
        with file_path.open(
            mode = 'r',
            encoding = 'utf-8',
            newline = ''
        ) as csv_file:

            reader = csv.DictReader(csv_file)

            return list(reader)
    def _row_to_text(self, row):
        '''
         Convierte una fila del CSV en un texto estructurado.
        '''
        lines = []
        for key, value in row:
            key = key.replace('_', ' ').capitalize()
            lines.append(f'{key}: {value}')

        return '\n'.join(lines)
        
    