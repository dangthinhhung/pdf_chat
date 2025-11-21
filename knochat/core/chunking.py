from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from configs.settings import settings

class Chunker:
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len
        )

    def split_text(self, text: str) -> List[str]:
        """Split text into chunks using sliding window."""
        return self.splitter.split_text(text)
