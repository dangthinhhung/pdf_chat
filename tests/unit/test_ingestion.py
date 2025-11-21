import unittest
from unittest.mock import MagicMock, patch
from knochat.core.ingestion import PDFIngestion
from langchain_core.documents import Document

class TestPDFIngestion(unittest.TestCase):
    def setUp(self):
        self.ingestion = PDFIngestion()

    @patch("knochat.core.ingestion.PdfReader")
    @patch("builtins.open", new_callable=MagicMock)
    @patch("knochat.core.ingestion.os.path.basename")
    @patch("knochat.core.ingestion.PDFIngestion.compute_file_id")
    @patch("knochat.core.ingestion.PDFIngestion.save_page_previews")
    def test_process(self, mock_save_previews, mock_compute_id, mock_basename, mock_open, mock_pdf_reader):
        # Setup mocks
        mock_compute_id.return_value = "test_file_id"
        mock_basename.return_value = "test.pdf"
        
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Test content"
        mock_pdf_reader.return_value.pages = [mock_page]
        
        # Execute
        chunks, file_id = self.ingestion.process("dummy/path/test.pdf")
        
        # Verify
        self.assertEqual(file_id, "test_file_id")
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].page_content, "Test content")
        self.assertEqual(chunks[0].metadata["file_id"], "test_file_id")

if __name__ == '__main__':
    unittest.main()
