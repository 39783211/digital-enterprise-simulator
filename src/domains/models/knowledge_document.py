from dataclasses import dataclass, field
from typing import Any

@dataclass
class KnowledgeDocument:
    '''
    Representa un documento cargado desde cualquier fuente de datos.

    Este objeto unifica el formato de los documentos antes de ser
    procesados por el TextSplitter.
    '''

    id: str
    title: str
    content: str
    metadata: dict[str,Any] = field(default_factory=dict)