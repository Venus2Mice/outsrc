import os

class Config:
    EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    LLM_MODEL_NAME = "gpt-oss:120b-cloud"
    DATA_DIR = "data"
    
    # RAG Settings (Default)
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 100
    K_RETRIEVAL = 3
    
    @staticmethod
    def ensure_dirs():
        if not os.path.exists(Config.DATA_DIR):
            os.makedirs(Config.DATA_DIR)
