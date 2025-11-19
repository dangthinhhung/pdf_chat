import os
import uuid
import shutil
import hashlib
from pathlib import Path
from PyPDF2 import PdfReader, PdfWriter

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from knochat.services.halong_service import HalongONNXEmbedder


class PDFProcessor:
    def __init__(self, storage_path="storage/index"):
        self.text_splitter = RecursiveCharacterTextSplitter(
            separators=None,
            chunk_size=256,
            chunk_overlap=32
        )

        self.embedder = HalongONNXEmbedder(model_dir="configs/onnx_models/Halong", batch_size=32)

        class LangchainCompatibleEmbedder(Embeddings):
            def embed_documents(_, texts):
                return self.embedder.embed(texts).tolist()
            def embed_query(_, text):
                return self.embedder.embed([text])[0].tolist()

        self.embeddings = LangchainCompatibleEmbedder()

        self.vectorstore = None
        self.docs = []
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)

    def extract_pages(self, pdf_path):
        reader = PdfReader(pdf_path)
        cleaned = []
        for page in reader.pages:
            text = page.extract_text() or ""
            text = text.replace("\n", "").strip()
            cleaned.append(text)
        return cleaned

    @staticmethod
    def compute_file_id(filepath):
        with open(filepath, "rb") as f:
            content = f.read()
        return hashlib.sha256(content).hexdigest()

    def index_pdf(self, pdf_path):
        self.load()
        file_id = self.compute_file_id(pdf_path)
        filename = os.path.basename(pdf_path)

        if file_id in [doc.metadata.get("file_id") for doc in self.docs]:
            print(f"[INFO] File '{filename}' (ID: {file_id}) đã được index trước đó.")
            return len([doc for doc in self.docs if doc.metadata["file_id"] == file_id]), file_id

        texts = self.extract_pages(pdf_path)

        # Save each page as a separate PDF for previewing
        page_dir = os.path.join("storage/pages", file_id)
        os.makedirs(page_dir, exist_ok=True)

        reader = PdfReader(pdf_path)
        for i, page in enumerate(reader.pages):
            writer = PdfWriter()
            writer.add_page(page)
            with open(os.path.join(page_dir, f"page-{i + 1}.pdf"), "wb") as f:
                writer.write(f)

        chunks = []
        for page_num, page_text in enumerate(texts):
            if page_text.strip():  # bỏ qua trang trống
                chunks.append(Document(
                    page_content=page_text,
                    metadata={
                        "file_id": file_id,
                        "filename": filename,
                        "page": page_num + 1
                    }
                ))

        self.docs.extend(chunks)
        self.vectorstore = FAISS.from_documents(self.docs, self.embeddings)
        self.vectorstore.save_local(self.storage_path)
        return len(chunks), file_id

    def query(self, question, top_k=3):
        if self.vectorstore is None:
            self.load()

        results = self.vectorstore.similarity_search_with_score(question, k=top_k)
        return results

    def load(self):
        if not os.path.exists(self.storage_path):
            return False

        try:
            self.vectorstore = FAISS.load_local(
                self.storage_path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            self.docs = list(self.vectorstore.docstore._dict.values())
            return True
        except Exception as e:
            print(f"[PDFProcessor] Failed to load vectorstore: {e}")
            return False

    def clear_storage(self):
        """Xoá toàn bộ dữ liệu."""
        storage_root = os.path.dirname(self.storage_path)
        try:
            if os.path.exists(storage_root):
                shutil.rmtree(storage_root)
            os.makedirs(self.storage_path, exist_ok=True)
            self.vectorstore = None
            self.docs = []
            print("[PDFProcessor] Entire storage cleared.")
            return True
        except Exception as e:
            print(f"[PDFProcessor] Failed to delete storage: {e}")
            return False