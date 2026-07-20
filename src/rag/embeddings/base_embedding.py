from abc import ABC, abstractmethod

from src.domains.models.knowledge_chunk import Knowledge_chunk


class BaseEmbeddingModel(ABC):
    '''
    Clase base para todos los modelos de embeddings.
    '''

    @abstractmethod
    def embed(
        self,
        chunks: list[Knowledge_chunk]
    ) -> list[Knowledge_chunk]:
        '''
        Genera embeddings para una colección de fragmentos.
        '''
        pass
