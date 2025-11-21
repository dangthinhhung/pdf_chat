import os
import hashlib
from pathlib import Path
from typing import List, Tuple
from PyPDF2 import PdfReader, PdfWriter
from langchain_core.documents import Document
from knochat.core.chunking import Chunker
from configs.settings import settings

import re

class PDFIngestion:
    def __init__(self):
        self.chunker = Chunker()

    @staticmethod
    def compute_file_id(filepath: str) -> str:
        with open(filepath, "rb") as f:
            content = f.read()
        return hashlib.sha256(content).hexdigest()

    def extract_pages(self, pdf_path: str) -> List[str]:
        reader = PdfReader(pdf_path)
        cleaned = []
        for page in reader.pages:
            text = page.extract_text() or ""
            # Remove null bytes
            text = text.replace("\x00", "")
            # Replace single newlines with space, keep double newlines (paragraphs)
            # This regex looks for a newline that is NOT preceded by a newline AND NOT followed by a newline
            text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
            cleaned.append(text)
        return cleaned

    def save_page_previews(self, pdf_path: str, file_id: str):
        """Save individual pages as PDFs for preview."""
        page_dir = settings.STORAGE_DIR / "pages" / file_id
        os.makedirs(page_dir, exist_ok=True)

        reader = PdfReader(pdf_path)
        for i, page in enumerate(reader.pages):
            writer = PdfWriter()
            writer.add_page(page)
            with open(page_dir / f"page-{i + 1}.pdf", "wb") as f:
                writer.write(f)

    def process(self, pdf_path: str) -> Tuple[List[Document], str]:
        file_id = self.compute_file_id(pdf_path)
        filename = os.path.basename(pdf_path)
        
        self.save_page_previews(pdf_path, file_id)
        
        page_texts = self.extract_pages(pdf_path)
        chunks = []
        
        for page_num, page_text in enumerate(page_texts):
            if not page_text.strip():
                continue
                
            # Split page text into smaller chunks
            page_chunks = self.chunker.split_text(page_text)
            
            for i, chunk_text in enumerate(page_chunks):
                chunks.append(Document(
                    page_content=chunk_text,
                    metadata={
                        "file_id": file_id,
                        "filename": filename,
                        "page": page_num + 1,
                        "chunk_index": i
                    }
                ))
        
        return chunks, file_id
