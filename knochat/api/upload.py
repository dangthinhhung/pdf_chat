import os
import time  # Đúng chỗ!
from flask_appbuilder.api import expose, BaseApi
from flask import request, jsonify
from knochat.preprocess.global_state import pdf_processor

UPLOAD_FOLDER = 'storage'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

class UploadRestApi(BaseApi):
    route_base = '/v1/'

    @expose("/upload", methods=['POST'])
    def upload_pdf(self):
        file = request.files.get('file')
        if not file or not file.filename.endswith('.pdf'):
            return jsonify({"error": "PDF file required"}), 400

        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        try:
            start = time.time()
            num_chunks, file_id = pdf_processor.index_pdf(filepath)
            duration = round(time.time() - start, 3)

            return jsonify({
                "message": "PDF processed successfully",
                "chunks": num_chunks,
                "file_id": file_id,
                "processing_time_sec": duration
            })
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @expose("/clear_all", methods=['POST'])
    def clear_database(self):
        try:
            pdf_processor.clear_storage()
            return jsonify({"message": "Storage has been deleted successfully"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500