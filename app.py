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
    # For dynamic models: list and swap to fix 'model not found'
    list_available_models,
)


def main():
    parser = argparse.ArgumentParser(
        description="Conversational app to query PDF(s) via natural language using Genkit + Grok (mocked in test). Supports multi-PDF with citations, conflict handling, and dynamic models (list/swap to fix 'model not found')."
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
    parser.add_argument(
        "--model",
        default=None,
        help="Grok model to use (default from .env DEFAULT_MODEL; e.g., grok-beta). Use --list-models to see available.",
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="List current available models from xAI API (or mock) and exit. Use to find valid model before swap.",
    )
    args = parser.parse_args()

    if not args.pdf:
        parser.print_help()
        sys.exit(1)

    # List models if flag (dynamic from API/mock to avoid 'model not found')
    if args.list_models:
        models = list_available_models(use_mock=args.test)
        print(models)
        sys.exit(0)

    # Initialize Genkit with mock if test flag , model from arg/.env
    genkit_config = init_genkit(use_mock=args.test)
    model = args.model or genkit_config.get("default_model", "grok-beta")
    print(f"App initialized in {'test/mock' if args.test else 'prod'} mode with Genkit.")
    print(f"Loaded PDFs: {args.pdf} | Using model: {model}")
    # Model passed downstream to flow for swap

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

    # Interactive conversational CLI loop (Phase 3+)
    # Always enters for natural language interaction with PDF info via Genkit/Grok
    # - If --test: mocks (rule-based + citations/conflicts)
    # - Else: real xAI Grok API call (RAG prompt; requires XAI_API_KEY - see README)
    # Simple history for context (list of Q&A); supports multi-PDF citations/conflicts
    # Error if no key for real (manual)
    print("\n=== Entering chat mode ===")
    print("Ask questions about the PDF content using natural language only.")
    print("Type 'quit' or 'exit' to end.")
    if args.test:
        print("(Powered by Genkit RAG flow + Grok mock; multi-PDF citations active)")
    else:
        print("(Powered by Genkit RAG flow + real xAI Grok; multi-PDF citations active)")
    conversation_history = []  # Simple history tracking
    while True:
        try:
            query = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if query.lower() in ["quit", "exit", ""]:
            break
        # Call Genkit chat flow with citations
        # use_mock=args.test: mocks if flag , else real Grok API (errors if no key)
        # model=...: for dynamic/list/swap to fix 'model not found'
        response = rag_chat_flow_with_citations(query, chunks, use_mock=args.test, model=model)
        print(f"Grok: {response}")
        # Update history (for potential multi-turn)
        conversation_history.append({"query": query, "response": response})
    print("\nChat ended. Thanks for using the app!")


if __name__ == "__main__":
    main()
