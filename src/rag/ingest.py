from pathlib import Path

from src.domains.models.knowledge_chunk import Knowledge_chunk
from src.rag.loaders.markdown_loader import Markdown_loader
from src.rag.loaders.csv_loader import Csv_loader
from src.rag.text_splitter.recursive_splitter import (
    Recursive_text_splitter,
)
from src.rag.embeddings.HF_embed_model import (
    HuggingFaceEmbeddingModel,
)


def generar_chunks(
    data_path: Path,
) -> list[Knowledge_chunk]:
    """
    Ejecuta el pipeline completo de ingesta.

    Flujo:
    1. Carga documentos Markdown.
    2. Carga documentos CSV.
    3. Divide los documentos en fragmentos.
    4. Genera embeddings.
    """

    documents = []

    print("1. Iniciando carga de documentos")

    markdown_loader = Markdown_loader(data_path)
    documents.extend(
        markdown_loader.load()
    )

    csv_loader = Csv_loader(data_path)
    documents.extend(
        csv_loader.load()
    )

    print(
        f"2. Documentos cargados: "
        f"{len(documents)}"
    )

    if not documents:
        raise RuntimeError(
            f"No se encontraron documentos en: {data_path}"
        )

    print("3. Iniciando división en chunks")

    splitter = Recursive_text_splitter(
        chunk_size=500,
        chunk_overlap=100,
    )

    chunks = splitter.split(documents)

    print(
        f"4. Chunks generados: "
        f"{len(chunks)}"
    )

    if not chunks:
        raise RuntimeError(
            "El splitter no generó chunks."
        )

    print("5. Iniciando embeddings")

    embedding_model = HuggingFaceEmbeddingModel()
    chunks = embedding_model.embed(chunks)

    print("6. Embeddings terminados")

    return chunks
