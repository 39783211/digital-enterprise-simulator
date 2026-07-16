from abc import ABC, abstractmethod
from pathlib import Path

from domains.models.knowledge_document import KnowledgeDocument

class BaseLoader(ABC):
    '''
    Clase base para todos los cargadores de documentos.

    Obliga a que cualquier loader implemente un método `load`
    para cargar información desde una fuente de datos.
    '''

    def __init__(self, path: Path):
        """
        Inicializa el loader con la carpeta que contiene los documentos.
        """
        self._path = path

    @abstractmethod
    def load(self):
        '''
        Carga la información desde una fuente de datos.

        Cada implementación decidirá cómo obtener los documentos.
        '''
        pass