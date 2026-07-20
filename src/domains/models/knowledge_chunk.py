from dataclasses import dataclass,field
from typing import Any

@dataclass
class Knowledge_chunk:
    '''
    Representa un fragmento de un documento de conocimiento.

    Es la unidad que será utilizada para generar embeddings y
    almacenarse en la base vectorial.
    '''
    id: str
    document_id: str
    chunk_index: int
    title: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    embedding: list[float] | None = None