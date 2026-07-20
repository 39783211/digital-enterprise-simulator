import hashlib
from pathlib import Path
import json

from src.rag.loaders.base_loader import BaseLoader
from src.domains.models.knowledge_document import KnowledgeDocument


class Markdown_loader(BaseLoader):
    """
    Cargador de documentos en formato Markdown.

    Se encarga de recorrer una carpeta, leer los archivos Markdown
    y convertirlos en documentos del dominio.
    """

    def __init__(self, path: Path):
        '''
         Inicializa el cargador.
        '''
        super().__init__(path)

    def load(self):
        '''
         Carga todos los documentos Markdown de la carpeta indicada.
        '''
        documents = []
        markdown_files = self._get_markdown_files()

        for file_path in markdown_files:
            document = self._load_document(file_path)
            documents.append(document)
        
        return documents
    
    def _get_markdown_files(self):
        '''
        Obtiene todos los archivos Markdown presentes en la carpeta.

        '''
        return list(self._path.rglob("*.md"))
    
    def _load_document(
        self,
        file_path: Path,
    ):
        """
        Construye un KnowledgeDocument a partir
        de un archivo Markdown.
        """

        content = self._read_markdown(file_path)
        metadata = self._read_metadata(file_path)

        metadata_document_id = metadata.pop(
            "document_id",
            file_path.stem,
        )

        title = metadata.pop(
                "titulo",
                file_path.stem,
            )

        ruta_normalizada = str(
            file_path.resolve()
        ).replace("\\", "/")

        ruta_hash = hashlib.sha256(
            ruta_normalizada.encode("utf-8")
        ).hexdigest()[:12]

        document_id = (
            f"{metadata_document_id}_"
            f"{ruta_hash}"
        )

        metadata["original_document_id"] = (
            metadata_document_id
        )

        metadata["ruta_archivo"] = (
            ruta_normalizada
        )

        return KnowledgeDocument(
            id=document_id,
            title=title,
            content=content,
            metadata=metadata,
        )
    

    def _read_markdown(self, file_path: Path) -> str:
        '''
        Lee el contenido de un archivo Markdown.

        '''
        return file_path.read_text(encoding="utf-8")

    def _read_metadata(self, file_path: Path) -> dict:
        '''
        Lee la metadata asociada al documento si existe.

        '''
        metadata_path = file_path.with_name(
        f"{file_path.stem}.metadata.json"
         )

        if metadata_path.exists():
            return json.loads(metadata_path.read_text(encoding="utf-8"))

        return {
        "source": file_path.parent.name,
        "file_name": file_path.name
        }
