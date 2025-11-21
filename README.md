# KnoChat PDF API 📄🤖

KnoChat PDF is a production-ready, RAG-based (Retrieval-Augmented Generation) application designed to enable intelligent conversations with PDF documents. It leverages a local lightweight LLM, hybrid retrieval strategies, and efficient vector indexing to provide accurate and context-aware answers.

## 🚀 Motivation & Use Cases

In an era of information overload, extracting specific insights from large PDF documents can be time-consuming. KnoChat PDF solves this by allowing users to:
-   **Instantly query** technical manuals, research papers, or legal contracts.
-   **Verify answers** with precise citations and source references.
-   **Run locally** ensuring data privacy and low latency without relying on external cloud APIs.

## ✨ Key Features

-   **📄 PDF Ingestion & Indexing**: robust PDF text extraction, sliding window chunking, and vector embedding.
-   **🔍 Advanced RAG Pipeline**:
    -   **Hybrid Retrieval**: Combines **BM25** (keyword matching) and **Vector Search** (semantic similarity via FAISS).
    -   **Halong Embedding**: Uses `hiieu/halong_embedding` optimized for Vietnamese/English semantic understanding.
    -   **Reranking (Optional)**: Cross-encoder reranking for high-precision context selection.
-   **🧠 Local Lightweight LLM**: Optimized for running local models (default: `Arcee-VyLinh`) using `llama-cpp-python`.
-   **📊 Metrics & Logging**: Real-time tracking of retrieval time, generation time, and total latency.
-   **🖥️ Streamlit UI**: A user-friendly chat interface with side-by-side reference viewing.
-   **🧪 Test Suite**: Comprehensive tests using `pytest`.

## 🏗️ Architecture & Folder Structure

The project follows a modular architecture separating the API, core logic, and configuration.

```
knochat-pdf-api/
├── app.py                 # Streamlit Frontend Application
├── server.py              # Flask API Server Entry Point
├── knochat/               # Main Package
│   ├── api/               # API Routes & Controllers
│   │   └── routes.py      # Endpoints: /upload, /chat, etc.
│   ├── core/              # RAG Core Logic
│   │   ├── chunking.py    # Text splitting strategies
│   │   ├── embedding.py   # Halong Embedding wrapper
│   │   ├── retrieval.py   # Hybrid Retriever (FAISS + BM25)
│   │   └── ingestion.py   # PDF processing pipeline
│   ├── llm/               # LLM Integration
│   └── utils/             # Utilities (Logging, etc.)
├── configs/               # Configuration & Settings
│   ├── settings.py        # Centralized settings (Env vars)
│   └── log.yml            # Logging config
├── storage/               # Local storage for indices & uploaded files
├── tests/                 # Unit & Integration Tests
└── logs/                  # Application Logs
```

## 🛠️ Tech Stack

-   **Language**: Python 3.10+
-   **API Framework**: Flask, Waitress
-   **Frontend**: Streamlit
-   **RAG & LLM**: LangChain, Llama-cpp-python, Transformers, Sentence-Transformers
-   **Vector Store**: FAISS (CPU)
-   **Search**: Rank-BM25
-   **PDF Processing**: PyMuPDF, PDFMiner, Unstructured

## � Future Roadmap & Optimization

### A) Model Optimization Strategies
-   **Model Quantization**: int8, int4, gguf formats for reduced memory usage.
-   **Pruning**: Removing redundant parameters to speed up inference.
-   **Distillation**: Training smaller student models from larger teacher models.
-   **Embedding Caching**: Storing embeddings to avoid re-computation.
-   **Hybrid Search Optimization**: Fine-tuning BM25 + vector weights.
-   **Latency Improvement**: Profiling and optimizing bottlenecks.
-   **Cross-Encoder Integration**: Adding a reranker for better precision.
-   **Prompt Engineering**: Optimizing system prompts for better LLM responses.
-   **Batching & Async Pipelines**: Parallel processing for higher throughput.

### B) Project Optimization & Expansion Ideas
-   **Multi-PDF Ingestion**: Support for uploading and querying multiple documents.
-   **Document-Level Metadata**: Enriching chunks with page numbers, titles, etc.
-   **Multi-User Sessions**: Managing separate chat contexts for different users.
-   **Conversational Memory**: Enabling multi-turn dialogue with history.
-   **Evaluation Pipeline**: Automated testing with datasets like RAGAS or BEIR.
-   **Agentic Extensions**: Giving the LLM tools (web search, calculator).
-   **Deployment**: Dockerizing the app and cloud deployment guides.

## �🔌 API Documentation

The API runs on port `4444` by default.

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
-   **Body**: `multipart/form-data` with `file` field.
-   **Response**:
```json
{
  "message": "Indexed 45 chunks.",
  "file_id": "a1b2c3d4...",
  "chunks": 45,
  "processing_time_sec": 1.23
}
```

### 3. Chat
**POST** `/v1/chat`
-   **Body**:
```json
{
  "question": "What is the main conclusion?",
  "file_id": "optional_file_id_filter"
}
```
-   **Response**:
```json
{
  "answer": "The main conclusion is...",
  "references": [
    {
      "filename": "doc.pdf",
      "page": 10,
      "score": 0.85,
      "content": "..."
    }
  ],
  "generation_time_sec": 2.5
}
```

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/dangthinhhung/pdf_chathttps://github.com/dangthinhhung/pdf_chat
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

### 4. Environment Configuration
The application uses `configs/settings.py` for configuration. You can override defaults using environment variables:
-   `HOST`: Server host (default: 0.0.0.0)
-   `PORT`: Server port (default: 4444)
-   `LLM_MODEL_PATH`: Path to local GGUF model.

## 🚀 How to Run

### Start the API Server
```bash
python server.py
```
*Server will start at http://0.0.0.0:4444*

### Start the Streamlit App
In a separate terminal:
```bash
streamlit run app.py
```
*Access the UI at http://localhost:8501*

## 🧪 Running Tests

Run the test suite using pytest:
```bash
pytest tests/
```
