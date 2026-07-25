"""Indexación de chunks en Elasticsearch a partir del pipeline de src/rag.

Ejecuta el pipeline Loaders -> TextSplitter -> Embeddings sobre los documentos
de SharePoint e Intranet (los que llevan metadata RBAC: area, nivel_acceso,
estado) reutilizando los componentes de ``src/rag``, y sube los chunks
resultantes -contenido + vector + metadata- al índice de Elasticsearch.

Uso:
    python -m src.retrieval.index_chunks [--recrear]
"""

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    # Los módulos de rag.* (Markdown_loader, Recursive_text_splitter, ...) usan
    # imports absolutos sin el prefijo "src.", así que necesitan "src/" en el path.
    sys.path.insert(0, str(SRC_DIR))

from rag.loaders.markdown_loader import Markdown_loader  # noqa: E402
from rag.text_splitter.recursive_splitter import Recursive_text_splitter  # noqa: E402

from src.retrieval.embedder import embed_passages  # noqa: E402
from src.retrieval.index_manager import crear_indice, indexar_chunks  # noqa: E402

BASE_DIR = Path(__file__).resolve().parents[2]
FUENTES_RBAC = [BASE_DIR / "data" / "sharepoint", BASE_DIR / "data" / "intranet"]

CAMPOS_METADATA = ("area", "nivel_acceso", "tipo", "version", "estado", "fecha", "fuente", "archivo")


def cargar_y_dividir() -> list:
    """Carga los documentos Markdown con metadata RBAC y los divide en chunks."""
    documentos = []
    for carpeta in FUENTES_RBAC:
        if carpeta.exists():
            documentos.extend(Markdown_loader(carpeta).load())

    splitter = Recursive_text_splitter()
    return splitter.split(documentos)


def construir_documentos_es(chunks: list) -> list[dict[str, object]]:
    """Genera los embeddings de los chunks y arma el _source para Elasticsearch."""
    if not chunks:
        return []

    vectores = embed_passages([chunk.content for chunk in chunks])

    documentos_es = []
    for chunk, vector in zip(chunks, vectores):
        fuente = {
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "chunk_index": chunk.chunk_index,
            "titulo": chunk.title,
            "contenido": chunk.content,
            "embedding": vector,
        }
        fuente.update({campo: chunk.metadata[campo] for campo in CAMPOS_METADATA if campo in chunk.metadata})
        documentos_es.append(fuente)

    return documentos_es


def ejecutar(recrear: bool = False) -> int:
    """Ejecuta el pipeline completo y devuelve la cantidad de chunks indexados."""
    crear_indice(recrear=recrear)

    chunks = cargar_y_dividir()
    print(f"Documentos divididos en {len(chunks)} chunks.")

    documentos_es = construir_documentos_es(chunks)
    total = indexar_chunks(documentos_es)
    print(f"Chunks indexados: {total}")
    return total


if __name__ == "__main__":
    ejecutar(recrear="--recrear" in sys.argv)
