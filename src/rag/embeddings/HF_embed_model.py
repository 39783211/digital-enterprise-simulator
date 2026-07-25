from langchain_huggingface import HuggingFaceEmbeddings

from src.domains.models.knowledge_chunk import Knowledge_chunk
from src.rag.embeddings.base_embedding import BaseEmbeddingModel


class HuggingFaceEmbeddingModel(BaseEmbeddingModel):
    """
    Implementación basada en Hugging Face.
    """

    def __init__(
        self,
        model_name: str = "intfloat/multilingual-e5-base",
    ):
        """
        Inicializa el modelo de embeddings.
        """
        self._model = HuggingFaceEmbeddings(
            model_name=model_name,
        )

    def embed(
        self,
        chunks: list[Knowledge_chunk],
    ):
        """
        Genera embeddings para todos los fragmentos.
        """
        texts = [
            chunk.content
            for chunk in chunks
        ]

        embeddings = self._model.embed_documents(
            texts
        )

        for chunk, embedding in zip(
            chunks,
            embeddings,
        ):
            chunk.embedding = embedding

        return chunks