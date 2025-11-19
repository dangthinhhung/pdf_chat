# knochat/preprocess/global_state.py
from knochat.preprocess.processor import PDFProcessor

# Singleton instance shared across all modules
pdf_processor = PDFProcessor()
pdf_processor.load()