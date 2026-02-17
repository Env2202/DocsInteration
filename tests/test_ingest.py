"""
Unit tests for PDF ingestion and chunking in Phase 2.
Tests run without real Genkit/Grok (mocks).
Run with: python -m unittest tests.test_ingest
"""

import unittest
from src.pdf_ingest import extract_text_from_pdfs, chunk_text


class TestPDFIngest(unittest.TestCase):
    """Test cases for PDF parsing and RAG prep."""

    def test_extract_text_from_pdfs_sample(self):
        """Test ingesting the sample PDF - should extract real text."""
        pdf_paths = ["data/sample.pdf"]
        text = extract_text_from_pdfs(pdf_paths)
        self.assertIsInstance(text, str)
        self.assertGreater(len(text), 0)
        # Check for known content from sample PDF
        self.assertIn("Sample PDF for Genkit App", text)
        self.assertIn("RAG", text)  # from sample

    def test_extract_text_placeholder(self):
        """Test fallback for invalid PDF path (uses placeholder for robustness)."""
        pdf_paths = ["nonexistent.pdf"]
        text = extract_text_from_pdfs(pdf_paths)
        self.assertIn("Placeholder content", text)
        self.assertIn("Grok", text)

    def test_chunk_text(self):
        """Test chunking produces multiple chunks for RAG."""
        sample_text = "Para1 content about AI.\n\nPara2 on Genkit and RAG.\n\nPara3 mock Grok."
        chunks = chunk_text(sample_text, chunk_size=20)
        self.assertGreater(len(chunks), 1)  # >1 chunks
        self.assertIsInstance(chunks, list)
        # Check AI appears in some chunk (due to split points)
        self.assertTrue(any("AI" in chunk for chunk in chunks))


if __name__ == "__main__":
    unittest.main()
