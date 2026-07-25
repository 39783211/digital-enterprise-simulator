from abc import ABC, abstractmethod

from src.domains.models.knowledge_document import KnowledgeDocument
from src.domains.models.knowledge_chunk import Knowledge_chunk


class BaseSplitter(ABC):
    """
    Clase base para todos los divisores de documentos.
    """

    @abstractmethod
    def split(self, documents: list[KnowledgeDocument]):
        """
        Divide documentos completos en fragmentos.
        """
        pass