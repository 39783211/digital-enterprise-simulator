from langchain_text_splitters import RecursiveCharacterTextSplitter

from domains.models.knowledge_document import KnowledgeDocument
from domains.models.knowledge_chunk import Knowledge_chunk
from rag.text_splitter.base_splitter import BaseSplitter

class Recursive_text_splitter(BaseSplitter):
    '''
    Implementación de un divisor de texto basado en
    RecursiveCharacterTextSplitter de LangChain.
    '''

    def __init__(
            self,
            chunk_size: int = 1000,
            chunk_overlap: int = 200
    ):
        '''
        Inicializa el divisor de texto
        '''
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
    
    def split(self, documents):
        '''
        Divide una colección de documentos en fragmentos.
        '''
        chunks = []
        for document in  documents:
            chunks.extend(
                self._split_document(document)
            )
        return chunks
    
    def _split_document(self, document):
        '''
        Divide un documento de conocimiento en varios fragmentos.
        '''
        chunks = []

        split_contents = self._splitter.split_text(document.content)

        for index, content in enumerate(split_contents):

            chunk = self._create_chunk(
                document=document,
                chunk_content=content,
                chunk_index=index
            )

            chunks.append(chunk)

        return chunks
    
    def _create_chunk(
            self,
            document,
            chunk_content,
            chunk_index
    ):
        '''
        Crea un fragmento de conocimiento a partir de un documento.
        '''
        return Knowledge_chunk(
        id=f"{document.id}_chunk_{chunk_index}",
        document_id=document.id,
        chunk_index=chunk_index,
        title=document.title,
        content=chunk_content,
        metadata=document.metadata.copy()
    ) 