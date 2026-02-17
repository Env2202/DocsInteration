"""
Unit tests for Genkit chat flow and Grok mock in Phase 3.
Ensures RAG responses, mock behavior, no real calls.
Run with: python -m unittest tests.test_chat
"""

import unittest
from src.genkit_mock import (
    rag_chat_flow,
    mock_grok_response,
    retrieve_chunks_from_pdfs,
    # New for multi-PDF citations + conflict
    retrieve_cited_chunks_from_pdfs,
    rag_chat_flow_with_citations,
    mock_grok_response_with_citations,
)


class TestChatFlow(unittest.TestCase):
    """Test cases for conversational RAG and mock Grok."""

    @classmethod
    def setUpClass(cls):
        """Ingest sample PDF chunks once for tests (old + new cited for multi-PDF)."""
        # Old for compat
        cls.sample_chunks = retrieve_chunks_from_pdfs(["data/sample.pdf"])
        # New cited chunks for citations/conflict tests (multi-PDF incl sample2)
        cls.cited_chunks = retrieve_cited_chunks_from_pdfs(["data/sample.pdf", "data/sample2.pdf"])
        assert len(cls.sample_chunks) > 0, "Chunks required for tests"
        assert len(cls.cited_chunks) > 0, "Cited chunks required"

    def test_mock_grok_response_rules(self):
        """Test rule-based Grok mock returns PDF-based natural lang responses."""
        context = "\n".join(self.sample_chunks[:2])
        # Test summary rule
        resp = mock_grok_response("What is the main topic?", context)
        self.assertIn("main topic", resp)
        self.assertIn("Genkit", resp)  # PDF ref
        # Test RAG rule
        resp = mock_grok_response("Explain RAG", context)
        self.assertIn("RAG", resp)
        # Generic (query that misses other rules to hit else clause)
        resp = mock_grok_response("How does the application function?", context)
        self.assertIn("From the PDF content", resp)
        self.assertNotIn("real API", resp)  # confirms mock

    def test_rag_chat_flow(self):
        """Test Genkit chat flow uses retriever + mock Grok."""
        query = "What is the main topic of the PDF?"
        response = rag_chat_flow(query, self.sample_chunks, use_mock=True)
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 0)
        self.assertIn("Based on the PDF", response)  # mock signature from summary rule
        # Ensures context incorporated (RAG)
        self.assertIn("genkit", response.lower())

    def test_chat_flow_no_chunks(self):
        """Test error handling in flow for empty context."""
        response = rag_chat_flow("Any query", [], use_mock=True)
        self.assertEqual(response, "No PDF context available.")

    # New tests for multi-PDF citations + conflicts
    def test_mock_grok_with_citations(self):
        """Test enhanced mock adds citations [PDF:xxx] and detects conflicts."""
        resp = mock_grok_response_with_citations("What is the main topic?", self.cited_chunks)
        self.assertIn("Citations:", resp)  # e.g., [sample.pdf], [sample2.pdf]
        self.assertIn("[sample.pdf]", resp)
        self.assertIn("[sample2.pdf]", resp)
        # Conflict detection for topic query (AI vs climate)
        self.assertIn("WARNING: Conflicting info", resp)
        self.assertIn("see citations", resp)

    def test_rag_chat_flow_with_citations(self):
        """Test Genkit flow with citations; multi-PDF + conflict handling."""
        query = "What is the main topic?"
        response = rag_chat_flow_with_citations(query, self.cited_chunks, use_mock=True)
        self.assertIn("Citations:", response)
        self.assertIn("Conflicting info", response)  # from sample1/2
        self.assertIn("Grok mock", response)  # from base mock rule


if __name__ == "__main__":
    unittest.main()
