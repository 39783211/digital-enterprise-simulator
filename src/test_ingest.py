from pathlib import Path

from src.rag.ingest import generar_chunks


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data"


def main() -> None:
    chunks = generar_chunks(DATA_PATH)

    print(f"Chunks generados: {len(chunks)}")

    if not chunks:
        raise RuntimeError(
            "No se generaron chunks."
        )

    chunk = chunks[0]

    print(f"\nChunk ID: {chunk.id}")
    print(f"Documento: {chunk.document_id}")
    print(f"Índice: {chunk.chunk_index}")
    print(f"Título: {chunk.title}")
    print(f"Metadata: {chunk.metadata}")
    print(
        f"Dimensión embedding: "
        f"{len(chunk.embedding)}"
    )


if __name__ == "__main__":
    main()