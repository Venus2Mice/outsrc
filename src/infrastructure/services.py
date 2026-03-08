import os
from typing import List, Any
from langchain_community.document_loaders import PDFPlumberLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain_core.retrievers import BaseRetriever
from langchain_core.documents import Document
from typing import List
from langchain_community.llms import Ollama
from sentence_transformers import CrossEncoder
from src.core.interfaces import IDocumentLoader, ITextSplitter, IVectorStore, ILLM
from src.core.config import Config
from typing import Optional
from langchain_core.callbacks import CallbackManagerForRetrieverRun

class EnsembleRetriever(BaseRetriever):
    retrievers: List[BaseRetriever]
    weights: Optional[List[float]] = None

    def _get_relevant_documents(self, query: str, *, run_manager: CallbackManagerForRetrieverRun) -> List[Document]:
        results = {}
        for i, retriever in enumerate(self.retrievers):
            w = self.weights[i] if self.weights else 1.0
            for doc in retriever.invoke(query):
                key = doc.page_content
                if key not in results:
                    results[key] = (doc, 0)
                results[key] = (doc, results[key][1] + w)
        sorted_docs = sorted(results.values(), key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in sorted_docs]

class PDFLoader(IDocumentLoader):
    def load(self, file_path: str) -> List[Any]:
        loader = PDFPlumberLoader(file_path)
        return loader.load()

class DocxLoader(IDocumentLoader):
    def load(self, file_path: str) -> List[Any]:
        loader = Docx2txtLoader(file_path)
        return loader.load()

class UniversalLoader(IDocumentLoader):
    def __init__(self):
        self._loaders = {
            ".pdf": PDFLoader(),
            ".docx": DocxLoader()
        }

    def load(self, file_path: str) -> List[Any]:
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in self._loaders:
            print(f"Bỏ qua file {file_path}: Định dạng {ext} chưa được hỗ trợ.")
            return []
        try:
            return self._loaders[ext].load(file_path)
        except Exception as e:
            print(f"Lỗi khi đọc file {file_path}: {str(e)}")
            return []

class LangChainSplitter(ITextSplitter):
    def split(self, documents: List[Any], chunk_size: int, chunk_overlap: int) -> List[Any]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size, 
            chunk_overlap=chunk_overlap
        )
        return splitter.split_documents(documents)

class FAISSVectorStore(IVectorStore):
    def __init__(self, embeddings: Any):
        self.embeddings = embeddings
        self.vector_store = None
        self.ensemble_retriever = None

    def create(self, documents: List[Any], embeddings: Any) -> Any:
        self.vector_store = FAISS.from_documents(documents, embeddings)
        # Lấy top 10 để phục vụ Re-ranking sau này (nếu cần)
        faiss_retriever = self.vector_store.as_retriever(search_kwargs={"k": 10})
        
        bm25_retriever = BM25Retriever.from_documents(documents)
        bm25_retriever.k = 10
        
        self.ensemble_retriever = EnsembleRetriever(
            retrievers=[bm25_retriever, faiss_retriever],
            weights=[0.5, 0.5]
        )
        return self.vector_store

    def retrieve(self, query: str, k: int = Config.K_RETRIEVAL) -> List[Any]:
        if not self.ensemble_retriever:
            raise ValueError("Hybrid search retriever not initialized.")
        try:
            return self.ensemble_retriever.invoke(query)
        except Exception as e:
            print(f"Lỗi truy vấn Vector Store: {str(e)}")
            return []

    def clear(self) -> None:
        self.vector_store = None
        self.ensemble_retriever = None

class OllamaLLM(ILLM):
    def __init__(self, model_name: str = Config.LLM_MODEL_NAME):
        self.llm = Ollama(model=model_name)

    def generate(self, prompt: str) -> str:
        try:
            return self.llm.invoke(prompt)
        except Exception as e:
            raise RuntimeError(f"Lỗi giao tiếp với Ollama LLM: {str(e)}. Vui lòng kiểm tra tiến trình Ollama.")

    def is_available(self) -> bool:
        try:
            # Thử gọi một lệnh đơn giản để kiểm tra kết nối
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            return response.status_code == 200
        except Exception:
            return False

class EmbeddingManager:
    @staticmethod
    def get_huggingface_embeddings():
        return HuggingFaceEmbeddings(
            model_name=Config.EMBEDDING_MODEL_NAME,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

class CrossEncoderReRanker:
    """
    Kỹ thuật Re-ranking (Câu hỏi 9): 
    Sử dụng mô hình Cross-Encoder để chấm điểm lại độ liên quan giữa Query và Context.
    """
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model = CrossEncoder(model_name, device='cpu')

    def rerank(self, query: str, documents: List[Any], top_k: int = 3) -> List[Any]:
        if not documents:
            return []
            
        try:
            pairs = [[query, doc.page_content] for doc in documents]
            scores = self.model.predict(pairs)
            
            for i, doc in enumerate(documents):
                doc.metadata["re_rank_score"] = float(scores[i])
                
            reranked_docs = sorted(documents, key=lambda x: x.metadata["re_rank_score"], reverse=True)
            return reranked_docs[:top_k]
        except Exception as e:
            print(f"Lỗi Re-ranking: {str(e)}. Trả về tài liệu gốc.")
            return documents[:top_k]
