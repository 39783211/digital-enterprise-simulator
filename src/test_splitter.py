from pathlib import Path

from rag.loaders.markdown_loader import Markdown_loader
from rag.text_splitter.recursive_splitter import Recursive_text_splitter

markdown_loader = Markdown_loader(Path("../data/sharepoint"))

documents = markdown_loader.load()

splitter = Recursive_text_splitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = splitter.split(documents)

print(f"Documentos: {len(documents)}")
print(f"Chunks: {len(chunks)}")

chunk = chunks[0]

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