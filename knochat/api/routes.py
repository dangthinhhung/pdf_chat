import os
import time
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from knochat.core.ingestion import PDFIngestion
from knochat.core.retrieval import Retriever
from knochat.llm.client import get_llm_client
from knochat.llm.prompts import Prompts
from configs.settings import settings

from knochat.core.registry import FileRegistry

api_bp = Blueprint('api', __name__, url_prefix='/v1')

# Initialize services
ingestion = PDFIngestion()
retriever = Retriever()
registry = FileRegistry()
llm_client = get_llm_client("llamacpp") # Default to LlamaCpp

@api_bp.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "version": "1.0.0"})

@api_bp.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and file.filename.lower().endswith('.pdf'):
        filename = secure_filename(file.filename)
        temp_path = os.path.join(settings.STORAGE_DIR, filename)
        os.makedirs(settings.STORAGE_DIR, exist_ok=True)
        file.save(temp_path)
        
        try:
            start_time = time.time()
            chunks, file_id = ingestion.process(temp_path)
            
            # Check if already indexed
            if not retriever.file_exists(file_id):
                count = retriever.add_documents(chunks)
                msg = f"Indexed {count} chunks."
            else:
                msg = "File already indexed."
                
            processing_time = round(time.time() - start_time, 2)
            
            # Clean up temp file
            os.remove(temp_path)
            
            # Register file
            registry.add_file(file_id, filename, {
                "uploaded_at": time.time(),
                "chunks": len(chunks)
            })
            
            return jsonify({
                "message": msg,
                "file_id": file_id,
                "chunks": len(chunks),
                "processing_time_sec": processing_time
            })
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return jsonify({"error": "Invalid file type. Only PDF allowed."}), 400

@api_bp.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    question = data.get('question')
    file_id = data.get('file_id')
    
    if not question:
        return jsonify({"error": "Question is required"}), 400
        
    try:
        start_time = time.time()
        
        # 1. Retrieve
        filter_dict = {"file_id": file_id} if file_id else None
        results = retriever.query(question, filter=filter_dict)
        
        if not results:
            return jsonify({
                "answer": "I couldn't find any relevant information in the uploaded documents.",
                "references": []
            })
            
        # 2. Construct Context
        context_blocks = [doc.page_content for doc, _ in results]
        context = "\n---\n".join(context_blocks)
        
        # 3. Generate Answer
        prompt = Prompts.RAG_ANSWER.format(question=question, context=context)
        answer = llm_client.generate(prompt)
        
        generation_time = round(time.time() - start_time, 2)
        
        references = [
            {
                "file_id": doc.metadata.get("file_id"),
                "filename": doc.metadata.get("filename"),
                "page": doc.metadata.get("page"),
                "chunk_index": doc.metadata.get("chunk_index", 0),
                "score": round(float(score), 4),
                "content": doc.page_content[:200] + "..."
            }
            for doc, score in results
        ]
        
        return jsonify({
            "answer": answer,
            "references": references,
            "generation_time_sec": generation_time
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/files', methods=['GET'])
def list_files():
    files = registry.list_files()
    return jsonify({"files": files})

@api_bp.route('/clear_all', methods=['POST'])
def clear_all():
    import shutil
    from pathlib import Path
    
    # Clear vector store
    retriever_cleared = retriever.clear_storage()
    
    # Clear registry
    registry.clear()
    
    # Clear pages directory
    pages_dir = Path(settings.STORAGE_DIR) / "pages"
    if pages_dir.exists():
        shutil.rmtree(pages_dir, ignore_errors=True)
        
    if retriever_cleared:
        return jsonify({"message": "Storage and files cleared successfully"})
    else:
        return jsonify({"error": "Failed to clear vector storage"}), 500