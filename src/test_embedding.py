from pathlib import Path

from rag.loaders.markdown_loader import Markdown_loader
from rag.text_splitter.recursive_splitter import Recursive_text_splitter
from rag.embeddings.HF_embed_model import HuggingFaceEmbeddingModel


loader = Markdown_loader(
    Path("../data/sharepoint")
)

documents = loader.load()

splitter = Recursive_text_splitter()

chunks = splitter.split(documents)

embedding_model = HuggingFaceEmbeddingModel()

embedded_chunks = embedding_model.embed(chunks)

chunk = embedded_chunks[0]

print(chunk.id)

print(len(chunk.embedding))

print(chunk.embedding[:5])