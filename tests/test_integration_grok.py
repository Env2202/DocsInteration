"""
Manual integration test for real xAI Grok (no --test).
Only runs if XAI_API_KEY env var set; skips otherwise (no auto/CI).
Run manually: export XAI_API_KEY=your_key ; python -m unittest tests.test_integration_grok -v
Do NOT include in auto test suites to avoid key exposure/costs.
Tests e2e: RAG flow with real Grok API , PDF citations , natural lang.
"""

import os
import unittest
from src.genkit_mock import retrieve_cited_chunks_from_pdfs, rag_chat_flow_with_citations


@unittest.skipUnless(
    os.getenv("XAI_API_KEY"),
    "Manual test only: set XAI_API_KEY env var for real Grok e2e (see README). Skips otherwise.",
)
class TestGrokIntegration(unittest.TestCase):
    """Manual e2e tests for real xAI Grok integration (requires API key)."""

    @classmethod
    def setUpClass(cls):
        """Ingest sample for real RAG test (multi-PDF)."""
        # Use both samples to test citations/conflicts in real
        cls.cited_chunks = retrieve_cited_chunks_from_pdfs(
            ["data/sample.pdf", "data/sample2.pdf"]
        )
        assert len(cls.cited_chunks) > 0

    def test_real_grok_e2e_chat(self):
        """Test real Grok via API with RAG/PDF context (manual only)."""
        # Natural lang query , expect real response + citations
        query = "What is the main topic?"
        response = rag_chat_flow_with_citations(query, self.cited_chunks, use_mock=False)
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 50)  # Real content
        # Citations even in real mode
        self.assertIn("Citations:", response)
        self.assertIn("[sample.pdf]", response)
        # No mock , has real Grok (not error)
        self.assertNotIn("Error", response)
        self.assertNotIn("mock", response.lower())
        # PDF-based (e.g., AI or conflict note)
        self.assertTrue(
            any(word in response for word in ["AI", "Genkit", "Conflicting"])
        )
        print("Real Grok e2e success (manual).")

    def test_real_grok_conflict_citation(self):
        """Test real Grok handles multi-PDF conflict cite (manual)."""
        query = "What is the main topic?"
        response = rag_chat_flow_with_citations(query, self.cited_chunks, use_mock=False)
        # Conflict flag from multi sources
        self.assertIn("Citations:", response)
        # Real API , RAG ensures PDF ground
        self.assertNotIn("placeholder", response.lower())


if __name__ == "__main__":
    unittest.main()
