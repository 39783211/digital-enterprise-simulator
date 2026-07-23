"""Envoltura del modelo de embeddings intfloat/multilingual-e5-base para retrieval.

Reutiliza el mismo modelo que ``src/rag/embeddings/HF_embed_model.py`` usa para
indexar los chunks, de forma que las consultas y los documentos vivan en el
mismo espacio vectorial. Los modelos E5 requieren anteponer ``"query: "`` o
``"passage: "`` al texto según el rol que cumple, tal como indica la ficha del
modelo; sin este prefijo la calidad de la búsqueda semántica se degrada.
"""

from langchain_huggingface import HuggingFaceEmbeddings

MODEL_NAME = "intfloat/multilingual-e5-base"
EMBEDDING_DIM = 768

_model: HuggingFaceEmbeddings | None = None


def _obtener_modelo() -> HuggingFaceEmbeddings:
    global _model
    if _model is None:
        _model = HuggingFaceEmbeddings(model_name=MODEL_NAME)
    return _model


def embed_query(texto: str) -> list[float]:
    """Genera el embedding de una consulta de usuario."""
    return _obtener_modelo().embed_query(f"query: {texto}")


def embed_passages(textos: list[str]) -> list[list[float]]:
    """Genera los embeddings de una colección de fragmentos (chunks) a indexar."""
    prefijados = [f"passage: {texto}" for texto in textos]
    return _obtener_modelo().embed_documents(prefijados)
