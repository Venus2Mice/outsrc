from typing import List, Any, Dict
import os
import re
from src.core.interfaces import IDocumentLoader, ITextSplitter, IVectorStore, ILLM
from src.core.config import Config
from src.infrastructure.services import CrossEncoderReRanker
from langchain_core.prompts import PromptTemplate

class RAGEngine:
    def __init__(self, loader: IDocumentLoader, splitter: ITextSplitter, 
                 vector_store: IVectorStore, llm: ILLM, embeddings: Any,
                 reranker: CrossEncoderReRanker = None):
        self.loader = loader
        self.splitter = splitter
        self.vector_store = vector_store
        self.llm = llm
        self.embeddings = embeddings
        self.reranker = reranker

    def ingest_documents(self, file_info_list: List[dict], chunk_size: int, chunk_overlap: int) -> dict:
        all_chunks = []
        successful_files = 0
        for file_info in file_info_list:
            try:
                documents = self.loader.load(file_info['path'])
                if not documents:
                    continue
                for doc in documents:
                    doc.metadata["source_file"] = file_info['name']
                    doc.metadata["page"] = doc.metadata.get("page", "N/A")
                
                chunks = self.splitter.split(documents, chunk_size, chunk_overlap)
                all_chunks.extend(chunks)
                successful_files += 1
            except Exception as e:
                print(f"Lỗi khi xử lý file {file_info['name']}: {str(e)}")
        
        if all_chunks:
            self.vector_store.create(all_chunks, self.embeddings)
        return {"total_chunks": len(all_chunks), "file_count": successful_files}

    def clear_all(self):
        self.vector_store.clear()

    def query(self, user_input: str, chat_history: List[dict] = None, use_rerank: bool = False, use_self_rag: bool = True) -> dict:
        logs = []
        confidence_score = 0.0
        
        # 1. Condense Question
        standalone_query = user_input
        if chat_history and len(chat_history) > 0:
            standalone_query = self._rewrite_query(user_input, chat_history)
            logs.append(f"🔄 Đã làm rõ ngữ cảnh: '{standalone_query}'")
            
        # 2. Retrieval (Hybrid Search)
        relevant_docs = self.vector_store.retrieve(standalone_query)
        
        # 3. Self-RAG Phase 1: Retrieval Grader (Câu hỏi 10)
        if use_self_rag:
            relevant_docs, relevance_score = self._grade_documents(standalone_query, relevant_docs)
            confidence_score += relevance_score * 0.4 # Chiếm 40% trọng số
            logs.append(f"⚖️ Đánh giá tài liệu: {relevance_score*100:.0f}% liên quan")
            
            if relevance_score < 0.3: # Nếu tài liệu quá kém, thử rewrite lại query để search sâu hơn
                logs.append("⚠️ Tài liệu không khớp, đang thử tìm kiếm chuyên sâu hơn...")
                standalone_query = self._deep_rewrite(standalone_query)
                relevant_docs = self.vector_store.retrieve(standalone_query)

        # 4. Re-ranking (Câu hỏi 9)
        if use_rerank and self.reranker and relevant_docs:
            relevant_docs = self.reranker.rerank(standalone_query, relevant_docs, top_k=3)
            logs.append("🚀 Đã tối ưu thứ hạng bằng Cross-Encoder")
        else:
            relevant_docs = relevant_docs[:3]
            
        context = "\n\n".join([doc.page_content for doc in relevant_docs])
        
        # 5. Generation
        prompt = self._build_conversational_prompt(context, user_input, chat_history)
        answer = self.llm.generate(prompt)
        
        # 6. Self-RAG Phase 2: Hallucination Check (Câu hỏi 10)
        if use_self_rag:
            h_score = self._check_hallucination(answer, context)
            confidence_score += h_score * 0.6 # Chiếm 60% trọng số
            logs.append(f"✅ Kiểm tra xác thực: {h_score*100:.0f}% tin cậy dựa trên tài liệu")

        return {
            "answer": answer,
            "sources": relevant_docs,
            "standalone_query": standalone_query,
            "confidence_score": min(confidence_score, 1.0),
            "logs": logs
        }

    def _grade_documents(self, query: str, documents: List[Any]) -> (List[Any], float):
        """Đánh giá xem các tài liệu tìm được có thực sự liên quan không"""
        if not documents: return [], 0.0
        
        doc_texts = "\n---\n".join([d.page_content[:200] for d in documents[:3]])
        prompt = f"""Ban la mot giam dinh vien tai lieu. Hay danh gia xem cac doan van ban sau co chua thong tin de tra loi cho cau hoi hay khong.
Cau hoi: {query}
Tai lieu:
{doc_texts}

Chi tra loi duy nhat mot con so tu 0 den 10 (10 la cực kỳ liên quan, 0 la khong lien quan).
Diem so: """
        
        res = self.llm.generate(prompt)
        try:
            score = float(re.search(r'\d+', res).group()) / 10.0
        except Exception:
            score = 0.5
        return documents, score

    def _check_hallucination(self, answer: str, context: str) -> float:
        """Kiểm tra xem câu trả lời có dựa trên ngữ cảnh hay không"""
        prompt = f"""Ban la mot chuyen gia kiem chung thong tin. Hay kiem tra xem cau tra loi sau co duoc ho tro boi ngu canh cung cap hay khong.
Ngu canh: {context[:1000]}
Cau tra loi: {answer}

Neu cau tra loi hoan toan dua tren ngu canh, tra loi 10. 
Neu cau tra loi co phan bia dat hoac khong co trong ngu canh, tra loi 0.
Chi tra loi duy nhat mot con so tu 0 den 10.
Diem so: """
        
        res = self.llm.generate(prompt)
        try:
            score = float(re.search(r'\d+', res).group()) / 10.0
        except Exception:
            score = 0.5
        return score

    def _deep_rewrite(self, query: str) -> str:
        prompt = f"Viet lai cau hoi sau thanh mot query tim kiem chi tiet hon, su dung cac tu khoa chuyen nganh: {query}"
        return self.llm.generate(prompt).strip()

    def _rewrite_query(self, user_input: str, chat_history: List[dict]) -> str:
        history_str = "\n".join([f"{m['role']}: {m['content']}" for m in chat_history[-3:]])
        prompt = f"""Dua tren lich su hoi thoai va cau hoi moi nhat, hay viet lai cau hoi do thanh mot cau hoi doc lap.
Lich su: {history_str}
Cau hoi: {user_input}
Standalone Question: """
        return self.llm.generate(prompt).strip()

    def _build_conversational_prompt(self, context: str, user_input: str, chat_history: List[dict]) -> str:
        history_str = "\n".join([f"{m['role']}: {m['content']}" for m in chat_history[-3:]]) if chat_history else ""
        is_vn = any(c in user_input.lower() for c in 'aaaaeeeiooouuuuyyyyd')
        
        if is_vn:
            template = "Su dung ngu canh: {context}\nLich su: {history}\nCau hoi: {user_input}\nTra loi bang tieng Viet ngan gon:"
        else:
            template = "Context: {context}\nHistory: {history}\nQuestion: {user_input}\nAnswer concisely:"
            
        return PromptTemplate.from_template(template).format(context=context, history=history_str, user_input=user_input)
