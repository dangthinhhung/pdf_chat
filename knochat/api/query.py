# knochat/api/query.py
import json
from flask_appbuilder.api import expose, BaseApi
from flask import request, Response, jsonify
from knochat.preprocess.global_state import pdf_processor
from knochat.services.ollama_service import OllamaService
import time

class QueryRestApi(BaseApi):
    route_base = '/v1/'

    @expose("/query", methods=['POST'])
    def query_vector(self):
        data = request.json
        question = data.get('question')
        if not question:
            return jsonify({"error": "Question is required"}), 400

        try:
            results = pdf_processor.query(question)
            if not results:
                return jsonify({"message": "No matching results found"}), 200

            response = [
                {
                    "file_id": doc.metadata.get("file_id"),
                    "filename": doc.metadata.get("filename"),
                    "page": doc.metadata.get("page"),
                    "score": round(float(score), 4),
                    "content": doc.page_content[:500]
                }
                for doc, score in results
            ]

            return Response(json.dumps(response, ensure_ascii=False),
                            content_type="application/json; charset=utf-8")
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @expose("/ask", methods=['POST'])
    def query_llm(self):
        try:
            data = request.get_json(force=True)
            question = data.get('question')

            if not question:
                return jsonify({"error": "Question is required"}), 400

            results = pdf_processor.query(question)
            if not results:
                return jsonify({"message": "No matching results found"}), 200

            context_blocks = [doc.page_content for doc, _ in results]
            context = "\n---\n".join(context_blocks)

            prompt = f"""Trả lời câu hỏi sau dựa trên nội dung tài liệu dưới đây:
    [Câu hỏi]: {question}
    [Nội dung liên quan]: 
    {context}
    Yêu cầu trả lời ngắn gọn đúng trọng tâm dựa trên tài liệu. Không thêm bớt, nếu không đủ thông tin thì trả lời không đủ
    """

            ollama = OllamaService(model_name="hf.co/QuantFactory/Arcee-VyLinh-GGUF:Q4_K_M")
            answer = ollama.call_llm(prompt)

            output = {
                "answer": answer,
                "references": [
                    {
                        "file_id": doc.metadata.get("file_id"),
                        "filename": doc.metadata.get("filename"),
                        "page": doc.metadata.get("page"),
                        "score": round(float(score), 4),
                        "content": doc.page_content[:1000]  # giới hạn nếu cần
                    }
                    for doc, score in results
                ]
            }

            return Response(json.dumps(output, ensure_ascii=False),
                            content_type="application/json; charset=utf-8")
        except Exception as e:
            print(f"[ERROR] {e}")
            return jsonify({"error": str(e)}), 500

    @expose("/test_query", methods=['POST'])
    def test_query(self):
        question = "Say hello to me"
        model = 'hf.co/hugging-quants/Llama-3.2-3B-Instruct-Q4_K_M-GGUF:Q4_K_M'
        ollama = OllamaService(model_name=model)
        answer = ollama.call_llm(question)

        return Response(json.dumps({
            "answer": answer
        }, ensure_ascii=False), content_type="application/json; charset=utf-8")