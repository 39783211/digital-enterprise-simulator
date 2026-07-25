from abc import ABC, abstractmethod
from pathlib import Path


class BaseLoader(ABC):
    """
    Clase base para todos los cargadores de documentos.
    """

    def __init__(self, path: Path):
        self._path = path

    @abstractmethod
    def load(self):
        pass