"""
Unit tests for PDF ingestion and chunking in Phase 2.
Tests run without real Genkit/Grok (mocks).
Run with: python -m unittest tests.test_ingest
"""

import unittest
from src.pdf_ingest import (
    extract_text_from_pdfs,
    chunk_text,
    # New for multi-PDF citations support
    extract_text_with_sources,
    chunk_text_with_sources,
)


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

    def test_extract_text_with_sources_multi_pdf(self):
        """Test extract with sources for multiple PDFs (citations support)."""
        pdf_paths = ["data/sample.pdf", "data/sample2.pdf"]
        extracted = extract_text_with_sources(pdf_paths)
        self.assertIsInstance(extracted, list)
        self.assertGreaterEqual(len(extracted), 2)  # >= per page/PDF
        self.assertIn("source", extracted[0])
        self.assertIn("text", extracted[0])
        sources = {e["source"] for e in extracted}
        self.assertEqual(len(sources), 2)  # unique PDFs tracked for citations
        self.assertIn("sample.pdf", extracted[0]["source"])
        self.assertIn("AI", extracted[0]["text"])  # from sample1
        # Conflict test: sample2 has opposing claim
        self.assertTrue(any("climate change" in e["text"] for e in extracted))

    def test_chunk_text_with_sources(self):
        """Test chunking preserves sources; >1 chunks, track per PDF for conflicts."""
        # Simulate extracted from multi-PDF
        mock_extracted = [
            {"text": "Para1 AI Genkit.\n\nPara2 RAG.", "source": "data/sample.pdf"},
            {"text": "Para1 climate conflict.", "source": "data/sample2.pdf"},
        ]
        cited_chunks = chunk_text_with_sources(mock_extracted, chunk_size=10)
        self.assertGreater(len(cited_chunks), 1)
        self.assertIsInstance(cited_chunks, list)
        self.assertIn("chunk", cited_chunks[0])
        self.assertIn("source", cited_chunks[0])
        # Sources tracked for citation/conflict handling
        sources = {c["source"] for c in cited_chunks}
        self.assertEqual(len(sources), 2)  # multi-PDF


if __name__ == "__main__":
    unittest.main()
