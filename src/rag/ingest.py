from pathlib import Path

from domains.models.knowledge_chunk import KnowledgeChunk

from rag.loaders.markdown_loader import MarkdownLoader
from rag.loaders.csv_loader import CsvLoader
from rag.text_splitter.recursive_splitter import RecursiveTextSplitter
from rag.embeddings.HF_embed_model import HuggingFaceEmbeddingModel


def generar_chunks(data_path: Path) -> list[KnowledgeChunk]:
    '''
    Ejecuta el pipeline completo de ingesta.

    Flujo:
        1. Carga documentos Markdown.
        2. Carga documentos CSV.
        3. Divide los documentos en fragmentos.
        4. Genera los embeddings.

    '''

    documents = []

    # SharePoint + Intranet
    markdown_loader = MarkdownLoader(data_path)
    documents.extend(markdown_loader.load())

    # CRM
    csv_loader = CsvLoader(data_path)
    documents.extend(csv_loader.load())

    # Splitter
    splitter = RecursiveTextSplitter()

    chunks = splitter.split(documents)

    # Embeddings
    embedding_model = HuggingFaceEmbeddingModel()

    chunks = embedding_model.embed(chunks)

    return chunks