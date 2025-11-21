# 📄 KnoChat PDF API

**KnoChat PDF API** is a production-ready, local Retrieval-Augmented Generation (RAG) system designed for chatting with PDF documents. It leverages advanced RAG techniques including sliding window chunking, hybrid search (BM25 + Vector), and cross-encoder reranking to deliver high-precision answers with strict hallucination guardrails.

Built with **Flask**, **LangChain**, **FAISS**, and **Llama.cpp**, it runs entirely locally using lightweight models optimized for both English and Vietnamese.

---

## 🚀 Features

- **Advanced RAG Pipeline**:
  - **Sliding Window Chunking**: Preserves context across segment boundaries (512 char size, 50 char overlap).
  - **Hybrid Search**: Combines **BM25** (keyword) and **FAISS** (vector) retrieval for optimal recall.
  - **Cross-Encoder Reranking**: Re-scores retrieved candidates using `ms-marco-MiniLM-L-6-v2` to maximize precision.
  - **Score Normalization**: Calibrated cosine similarity thresholds (0.15) to filter irrelevant context.

- **Local LLM & Embeddings**:
  - **LLM**: `Arcee-VyLinh-GGUF` (<3B params) running via `llama-cpp-python` for fast CPU inference.
  - **Embeddings**: `Halong Embedding` (state-of-the-art for Vietnamese/English).

- **Production-Ready API**:
  - RESTful endpoints for upload, chat, and file management.
  - Background processing for PDF ingestion.
  - Comprehensive logging and error handling.

- **Interactive UI**:
  - Streamlit-based chat interface.
  - Real-time latency metrics (Total, Retrieval, Generation).
  - Detailed reference display with relevance scores.

---

## 📂 Project Structure

```
knochat-pdf-api/
├── app.py                 # Streamlit Chat UI
├── server.py              # Flask API Entry Point
├── configs/               # Configuration
│   ├── settings.py        # Centralized settings (paths, models, params)
│   └── log.yml            # Logging config
├── knochat/               # Core Package
│   ├── api/               # API Routes
│   ├── core/              # RAG Logic
│   │   ├── chunking.py    # Sliding window splitter
│   │   ├── embedding.py   # Halong embedding wrapper
│   │   ├── ingestion.py   # PDF processing pipeline
│   │   ├── registry.py    # File metadata management
│   │   └── retrieval.py   # Hybrid retriever & reranker
│   ├── llm/               # LLM Integration
│   │   ├── client.py      # LlamaCpp client
│   │   └── prompts.py     # Strict RAG prompts
│   └── utils/             # Utilities (logging)
├── storage/               # Data Persistence
│   ├── index/             # FAISS Vector Store
│   └── files.json         # File Registry
├── tests/                 # Test Suite
│   ├── unit/              # Unit tests
│   ├── integration/       # API integration tests
│   ├── e2e_test.py        # End-to-end verification
│   └── evaluate_rag.py    # RAG performance evaluation
└── requirements.txt       # Dependencies
```

---

## 🛠️ Tech Stack

- **Language**: Python 3.10+
- **API Framework**: Flask
- **UI Framework**: Streamlit
- **Vector Store**: FAISS (Facebook AI Similarity Search)
- **LLM Inference**: llama-cpp-python (GGUF format)
- **Orchestration**: LangChain Core
- **NLP**: Sentence-Transformers, Rank-BM25

---

## ⚡ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/knochat-pdf-api.git
cd knochat-pdf-api
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download Models
The system automatically downloads models on first run, but you can pre-download:
- **Embedding**: `hiieu/halong_embedding`
- **Reranker**: `cross-encoder/ms-marco-MiniLM-L-6-v2`
- **LLM**: Ensure `models/Arcee-VyLinh.Q4_K_M.gguf` exists or update `LLM_MODEL_PATH` in `configs/settings.py`.

---

## 🏃‍♂️ Running the System

### Start the API Server
```bash
python server.py
```
*Server runs on `http://0.0.0.0:4444`*

### Start the Chat UI
```bash
streamlit run app.py
```
*UI accessible at `http://localhost:8501`*

---

## 🔌 API Documentation

### 1. Health Check
**GET** `/v1/health`
```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

### 2. Upload PDF
**POST** `/v1/upload`
- **Body**: `form-data` with `file` (PDF)
```bash
curl -X POST -F "file=@doc.pdf" http://localhost:4444/v1/upload
```

### 3. Chat
**POST** `/v1/chat`
- **Body**: JSON
```json
{
  "question": "What is the main conclusion?",
  "file_id": "optional_file_id_to_filter"
}
```
- **Response**:
```json
{
  "answer": "The conclusion is...",
  "references": [
    {
      "filename": "doc.pdf",
      "page": 10,
      "chunk_index": 2,
      "score": 0.85,
      "content": "..."
    }
  ],
  "generation_time_sec": 3.2
}
```

---

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run Unit & Integration Tests
pytest tests/

# Run End-to-End Test
python tests/e2e_test.py

# Run RAG Evaluation (Latency & Accuracy)
python tests/evaluate_rag.py
```

---

## 🗺️ Roadmap

- [x] Sliding Window Chunking
- [x] Hybrid Search (BM25 + Vector)
- [x] Cross-Encoder Reranking
- [x] Latency Metrics UI
- [ ] Multi-document summarization
- [ ] Chat history memory (Conversational RAG)
- [ ] Docker containerization
