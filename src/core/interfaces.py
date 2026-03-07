from abc import ABC, abstractmethod
from typing import List, Any
from langchain_core.documents import Document

class IDocumentLoader(ABC):
    @abstractmethod
    def load(self, file_path: str) -> List[Document]:
        pass

class ITextSplitter(ABC):
    @abstractmethod
    def split(self, documents: List[Document], chunk_size: int, chunk_overlap: int) -> List[Document]:
        pass

class IVectorStore(ABC):
    @abstractmethod
    def create(self, documents: List[Document], embeddings: Any) -> Any:
        pass
    
    @abstractmethod
    def retrieve(self, query: str, k: int) -> List[Document]:
        pass

    @abstractmethod
    def clear(self) -> None:
        pass

class ILLM(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass
