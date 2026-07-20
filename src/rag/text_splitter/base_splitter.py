from abc import ABC, abstractmethod

from domains.models.knowledge_document import KnowledgeDocument
from domains.models.knowledge_chunk import Knowledge_chunk

class BaseSplitter(ABC):
    '''
    Clase base para todos los divisores de documentos.
    '''

    @abstractmethod
    def split(self, documents: list[KnowledgeDocument]):

        '''
        Divide documentos completos en fragmentos.
        '''
        pass