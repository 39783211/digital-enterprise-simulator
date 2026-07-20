from pathlib import Path

from rag.loaders.markdown_loader import Markdown_loader

loader = Markdown_loader(
    Path("../data/sharepoint")
)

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

