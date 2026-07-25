from pathlib import Path

from src.rag.loaders.markdown_loader import Markdown_loader
from src.rag.text_splitter.recursive_splitter import Recursive_text_splitter
from src.rag.embeddings.HF_embed_model import HuggingFaceEmbeddingModel


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "sharepoint"

loader = Markdown_loader(DATA_PATH)

documents = loader.load()

splitter = Recursive_text_splitter()

chunks = splitter.split(documents)

embedding_model = HuggingFaceEmbeddingModel()

embedded_chunks = embedding_model.embed(chunks)

if not embedded_chunks:
    raise RuntimeError("No se generaron chunks con embeddings.")

chunk = embedded_chunks[0]

print(f"Chunk ID: {chunk.id}")
print(f"Dimensión embedding: {len(chunk.embedding)}")
print(f"Primeros valores: {chunk.embedding[:5]}")