#!/usr/bin/env python3
"""
Main entry point for the Conversational PDF Application.
Uses Google Genkit for AI flows, with Grok connection mocked under --test.
"""

import argparse
import sys
from src.genkit_mock import (
    init_genkit,
    run_echo_test,
    retrieve_chunks_from_pdfs,
    # New for multi-PDF citations + conflict handling
    retrieve_cited_chunks_from_pdfs,
    rag_chat_flow,
    rag_chat_flow_with_citations,
)


def main():
    parser = argparse.ArgumentParser(
        description="Conversational app to query PDF(s) via natural language using Genkit + Grok (mocked in test). Supports multi-PDF with citations and conflict handling."
    )
    parser.add_argument(
        "--pdf",
        nargs="+",
        help="Path(s) to one or more PDF files to ingest for querying.",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Enable test mode: mocks Grok/Genkit connections (no real API calls).",
    )
    args = parser.parse_args()

    if not args.pdf:
        parser.print_help()
        sys.exit(1)

    # Initialize Genkit with mock if test flag
    genkit_config = init_genkit(use_mock=args.test)
    print(f"App initialized in {'test/mock' if args.test else 'prod'} mode with Genkit.")
    print(f"Loaded PDFs: {args.pdf}")

    # Run basic Genkit test flow (retained for compatibility)
    run_echo_test("Hello from Genkit mock")

    # Ingest once via Genkit retriever (PDF chunks in memory for chat)
    # Use cited version for multi-PDF support, citations, and conflict handling
    # (old retriever retained for compat; demonstrates RAG from Phase 2)
    chunks = retrieve_cited_chunks_from_pdfs(args.pdf)  # List[dict] with sources
    print(f"Retrieved {len(chunks)} chunks from PDFs for conversational RAG (with citations).")

    # Error handling (Phase 3)
    # Covers no PDF arg (from parser), no chunks, interrupt, etc.
    if not chunks:
        print("Error: No content could be ingested from the provided PDF(s). Please check the file(s).")
        sys.exit(1)

    if args.test:
        # Phase 3: Interactive conversational CLI loop
        # Uses natural language only for user interaction with PDF info via Genkit/Grok mock
        # Simple history for context (list of Q&A)
        # Now supports multi-PDF citations/conflicts
        print("\n=== Entering chat mode ===")
        print("Ask questions about the PDF content using natural language only.")
        print("Type 'quit' or 'exit' to end. (Powered by Genkit RAG flow + Grok mock; multi-PDF citations active)")
        conversation_history = []  # Simple history tracking
        while True:
            try:
                query = input("\nYou: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if query.lower() in ["quit", "exit", ""]:
                break
            # Call Genkit chat flow with citations (mocked Grok; handles conflicts)
            response = rag_chat_flow_with_citations(query, chunks, use_mock=True)
            print(f"Grok: {response}")
            # Update history (for potential multi-turn)
            conversation_history.append({"query": query, "response": response})
        print("\nChat ended. Thanks for using the app!")
    else:
        # Non-test: basic mode only (extendable)
        print("Running in prod mode - chat loop skipped (add API key for full).")


if __name__ == "__main__":
    main()
