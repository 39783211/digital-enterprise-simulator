from pathlib import Path

from src.rag.loaders.markdown_loader import Markdown_loader
from src.rag.text_splitter.recursive_splitter import Recursive_text_splitter


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "sharepoint"

markdown_loader = Markdown_loader(DATA_PATH)

documents = markdown_loader.load()

splitter = Recursive_text_splitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = splitter.split(documents)

print(f"Documentos cargados: {len(documents)}")
print(f"Chunks generados: {len(chunks)}")

chunk = chunks[0]

print(f"\nID: {chunk.id}")
print(f"Documento: {chunk.document_id}")
print(f"Índice: {chunk.chunk_index}")
print(f"Título: {chunk.title}")
print(f"Metadata: {chunk.metadata}")

print("\nContenido:")
print(chunk.content)