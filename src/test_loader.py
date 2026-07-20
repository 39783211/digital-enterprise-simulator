from pathlib import Path

from src.rag.loaders.markdown_loader import Markdown_loader

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "sharepoint"

loader = Markdown_loader(DATA_PATH)

documents = loader.load()

print(f"Se han cargado {len(documents)} documentos\n")

document = documents[0]

print("ID:")
print(document.id)

print("\nTítulo:")
print(document.title)

print("\nMetadata:")
print(document.metadata)

print("\nPrimeros 300 caracteres:")
print(document.content[:300])