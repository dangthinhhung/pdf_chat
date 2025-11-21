import os
from pathlib import Path

class Settings:
    # Base Paths
    BASE_DIR = Path(__file__).resolve().parent.parent
    STORAGE_DIR = BASE_DIR / "storage"
    LOGS_DIR = BASE_DIR / "logs"
    
    # Model Configs
    EMBEDDING_MODEL_DIR = os.getenv("EMBEDDING_MODEL_DIR", "configs/onnx_models/Halong")
    LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "hf.co/QuantFactory/Arcee-VyLinh-GGUF:Q4_K_M")
    LLM_MODEL_PATH = os.getenv("LLM_MODEL_PATH", "models/Arcee-VyLinh.Q4_K_M.gguf")
    
    # Chunking Settings
    # Smaller chunks = more precise retrieval but may lose context
    # Larger chunks = more context but less precise
    CHUNK_SIZE: int = 500  # characters per chunk
    CHUNK_OVERLAP: int = 150  # overlap to preserve context across boundaries

    # Reranking Settings
    # Cross-encoder reranking improves relevance but adds latency (~0.1-0.5s)
    ENABLE_RERANKER: bool = False
    RERANKER_MODEL_NAME: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    
    # Retrieval Settings
    TOP_K: int = 3  # number of chunks to retrieve
    
    # Score Threshold (after sigmoid normalization, range 0-1)
    # - Embeddings are L2-normalized, so FAISS L2 distance is converted to cosine similarity
    # - Reranker logits are passed through sigmoid to get probabilities
    # - Lower threshold = more results but potentially less relevant
    # - Higher threshold = fewer but more confident results
    SCORE_THRESHOLD: float = 0.15  # Optimized for balance between recall and precision
    
    # Vector Store
    VECTOR_STORE_PATH = STORAGE_DIR / "index"
    
    # Server
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 4444))
    DEBUG = bool(int(os.getenv("DEBUG", 1)))

settings = Settings()
