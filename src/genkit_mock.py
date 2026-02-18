"""
Mock implementation for Google Genkit in Python.
This bridges Genkit concepts (flows, actions, plugins) for RAG/chat.
Grok (xAI) connection is mocked here; real plugin would use xAI API under Genkit.
Used for test mode (--test flag) to avoid external calls.
"""

from typing import List
import os
# Load .env for secure XAI_API_KEY (created from .env_sample)
# python-dotenv ensures key from .env without export; .env ignored in git
from dotenv import load_dotenv
load_dotenv()  # Loads XAI_API_KEY if .env present (overrides env if set)

# Updated for multi-PDF citations: use _with_sources funcs
from src.pdf_ingest import (
    extract_text_from_pdfs,
    chunk_text,
    extract_text_with_sources,
    chunk_text_with_sources,
)

# For real xAI Grok integration (OpenAI-compatible; used when not --test)
# Key from .env file (copy .env_sample to .env , add real value)
# See README for setup; manual tests only to avoid key exposure
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None  # Graceful if not installed


def init_genkit(use_mock=True):
    """
    Initialize Genkit config/flow.
    If use_mock=True (from --test), sets up mock model instead of Grok.
    Loads DEFAULT_MODEL from .env for real; exposes list_models for dynamic.
    Exposes retriever for RAG.
    """
    # Load default from .env_sample/.env (for hot swap , fix 'model not found')
    default_model = os.getenv("DEFAULT_MODEL", "grok-beta")
    config = {
        "framework": "genkit",
        "model": "grok-mock" if use_mock else default_model,
        "flows": ["echo_test", "rag_chat", "rag_chat_flow"],  # Full RAG conversational flow
        "actions": ["retrieve_chunks_from_pdfs", "retrieve_cited_chunks_from_pdfs"],  # Supports citations for multi-PDF + conflict handling
        "mock_mode": use_mock,
        "default_model": default_model,  # For CLI/swap
    }
    if use_mock:
        print("Genkit initialized with MOCK Grok model (no real API).")
    else:
        print(f"Genkit initialized with real Grok model: {default_model} (from .env; ensure valid).")
    return config


def run_echo_test(input_text: str):
    """
    Simple Genkit flow test: echo action for basic verification.
    In mock mode, simulates Genkit action execution.
    """
    # Simulate Genkit flow execution
    output = f"Echo from Genkit mock: {input_text.upper()}"
    print(output)
    return output


def retrieve_chunks_from_pdfs(pdf_paths: List[str]) -> List[str]:
    """
    Genkit action/plugin for retriever (mocked).
    - Ingests PDF(s) via pypdf.
    - Chunks text for RAG.
    - Returns list of chunks (simple in-mem; simulates Genkit retriever action).
    Input: PDF paths; Output: chunks ready for prompt/context.
    """
    # Simulate Genkit action: could be .action() wrapper in real Genkit
    print("Running Genkit mock retriever action...")
    full_text = extract_text_from_pdfs(pdf_paths)
    chunks = chunk_text(full_text)
    # Simple 'retrieval': return all chunks (keyword/ sim later)
    return chunks


def mock_grok_response(query: str, context: str) -> str:
    """
    Rule-based mock for Grok (xAI) responses when --test flag.
    - Uses retrieved PDF chunks as context only (RAG principle).
    - Keyword rules for varied natural lang answers.
    - No external API calls, no google-generativeai real invoke.
    - Ensures responses reference PDF info for conversational accuracy.
    """
    query_lower = query.lower()
    context_snippet = context[:300].replace("\n", " ").strip() if context else "the provided document"

    # Simple rule-based logic to simulate Grok's natural lang response
    if any(word in query_lower for word in ["summary", "main", "topic", "about"]):
        return f"Based on the PDF, the main topic is building AI conversational apps with Genkit and Grok. It covers PDF parsing, RAG chunking, and mocked responses for testing. (Grok mock)"
    elif any(word in query_lower for word in ["rag", "retriev", "chunk"]):
        return f"The PDF explains RAG: extract/chunk text from PDFs (using pypdf), retrieve relevant parts, then generate. This enables natural language interaction without hallucination. (Mocked)"
    elif "grok" in query_lower or "mock" in query_lower:
        return f"Grok is mocked here via --test to simulate xAI responses safely: e.g., '{context_snippet[:100]}...'. Real would use API. (Test mode active)"
    else:
        # Generic: tie back to context
        return f"From the PDF content: '{context_snippet}...'. This directly addresses '{query}' using only document info. (Simulated Grok natural language response)"


def rag_chat_flow(query: str, pdf_chunks: List[str], use_mock: bool = True) -> str:
    """
    Main Genkit flow for conversational RAG/chat.
    Steps (Genkit-style): 
    1. Retrieve chunks (input).
    2. Build prompt with context from PDF.
    3. Generate response via mock_grok_response (if test).
    Returns natural lang response based on PDF.
    """
    # Simulate Genkit flow orchestration
    print(f"Running Genkit RAG chat flow for query: '{query}'")
    if not pdf_chunks:
        return "No PDF context available."

    # Simple context: join top chunks (RAG retrieval)
    context = "\n".join(pdf_chunks[:3])  # limit for prompt

    # Prompt template (for illustration)
    prompt = f"""You are Grok. Answer based ONLY on this PDF context:
{context}

User query: {query}
Answer:"""

    if use_mock:
        # Call dedicated Grok mock for rule-based, context-grounded response
        # This ensures --test flag mocks fully
        response = mock_grok_response(query, context)
    else:
        # Would be: genkit.generate(model="grok", prompt=prompt) or xAI plugin
        response = "Real Grok response placeholder (set API key)."

    return response.strip()


def retrieve_cited_chunks_from_pdfs(pdf_paths: List[str]) -> List[dict]:
    """
    Updated Genkit retriever action for multi-PDF support with citations.
    - Uses source-aware extract/chunk from pdf_ingest.
    - Returns List[dict] {'chunk': str, 'source': path} 
    - Enables responses with [PDF:xxx] citations.
    - Careful conflict prep: sources tracked per chunk to detect diffs across PDFs.
    Input: multiple PDF paths; Output: cited chunks.
    """
    # Simulate Genkit action
    print("Running Genkit mock retriever action WITH CITATIONS for multi-PDF...")
    extracted = extract_text_with_sources(pdf_paths)
    cited_chunks = chunk_text_with_sources(extracted)
    # Return structured for downstream RAG/mock (sources preserved)
    return cited_chunks


def mock_grok_response_with_citations(query: str, cited_chunks: List[dict]) -> str:
    """
    Enhanced Grok mock for responses with citations from multiple PDFs.
    - Reuses rule-based logic from mock_grok_response.
    - Appends source cites e.g., [sample.pdf], [sample2.pdf].
    - Careful for conflicts: basic note if >1 source on same topic.
    """
    # Flatten context from cited chunks
    context = "\n".join([c.get("chunk", "") for c in cited_chunks[:3]])
    sources = {c.get("source", "unknown.pdf").split("/")[-1] for c in cited_chunks}
    # Base response from existing mock
    base_resp = mock_grok_response(query, context)
    # Add citations
    if sources:
        cites = ", ".join([f"[{s}]" for s in sorted(sources)])
        base_resp += f" Citations: {cites}"
    # Simple multi-source note
    if len(sources) > 1:
        base_resp += " (Info from multiple PDFs)"
    # Conflict handling: detect contradictory claims across sources (e.g., AI topic in sample.pdf vs climate in sample2.pdf)
    # Careful for topic queries to avoid misinformation; flag in response
    query_lower = query.lower()
    texts_lower = " ".join([c.get("chunk", "").lower() for c in cited_chunks])
    if any(w in query_lower for w in ["topic", "main", "about"]) and "ai" in texts_lower and "climate" in texts_lower:
        base_resp += " WARNING: Conflicting info across sources (e.g., AI vs. climate topic) - see citations."
    return base_resp


def rag_chat_flow_with_citations(query: str, cited_chunks: List[dict], use_mock: bool = True, model: str = None) -> str:
    """
    Genkit chat flow updated for multi-PDF citations.
    - Uses cited_chunks from retriever.
    - If use_mock=False (no --test): calls real xAI Grok API via OpenAI client (RAG prompt).
    - Requires XAI_API_KEY env var; errors gracefully if missing.
    - Real call: system prompt with PDF context + user query , model="grok-beta".
    - Compat for mock; full citations/conflict preserved.
    To integrate/test real: see README for xAI setup (manual only).
    """
    print(f"Running Genkit RAG chat flow WITH CITATIONS for query: '{query}'")
    if not cited_chunks:
        return "No PDF context available."

    # Flatten context from cited chunks for RAG prompt
    context = "\n".join([c.get("chunk", "") for c in cited_chunks[:3]])

    if use_mock:
        # Use cited version for source tracking in responses (test mode)
        response = mock_grok_response_with_citations(query, cited_chunks)
    else:
        # Real Grok integration via xAI API (OpenAI compat)
        # Setup: export XAI_API_KEY=your_key ; model grok-beta
        # Genkit-like: prompt engineering for RAG
        if OpenAI is None:
            return "Error: openai package not installed for real Grok. Run pip install openai."
        api_key = os.getenv("XAI_API_KEY")
        if not api_key:
            return "Error: XAI_API_KEY env var not set. See README for xAI Grok integration."
        try:
            client = OpenAI(
                api_key=api_key,
                base_url="https://api.x.ai/v1",
            )
            # RAG prompt: system context from PDF(s) + query
            messages = [
                {
                    "role": "system",
                    "content": f"You are Grok by xAI. Answer based ONLY on this PDF context (cite sources): {context}",
                },
                {"role": "user", "content": query},
            ]
            completion = client.chat.completions.create(
                model="grok-4-latest", #"grok-beta",
                messages=messages,
                max_tokens=500,
                temperature=0.7,
            )
            response = completion.choices[0].message.content.strip()
            # Append citations for multi-PDF even in real mode
            sources = {c.get("source", "").split("/")[-1] for c in cited_chunks}
            if sources:
                cites = ", ".join([f"[{s}]" for s in sorted(sources)])
                response += f" Citations: {cites}"
        except Exception as e:
            response = f"Error calling real Grok API: {str(e)}. Check key/credits."
    return response.strip()


def list_available_models(use_mock: bool = True) -> list:
    """
    Fetch current list of available models from xAI API (fixes 'model not found').
    - Mock mode: returns static list (for dev/no key).
    - Real: uses OpenAI client.models.list() to /v1/models endpoint.
    - Call manually or /models in chat ; update DEFAULT_MODEL in .env if needed.
    - Use latest from xAI docs/console if API changes.
    """
    if use_mock:
        # Mock list for test (common xAI models; extend as API updates)
        print("Mock models list (use --test):")
        return ["grok-beta", "grok-2-1212", "grok-2", "grok-2-latest", "grok-3", "grok-4-latest"]
    if OpenAI is None or not os.getenv("XAI_API_KEY"):
        print("Error: Cannot list real models - check openai/XAI_API_KEY in .env")
        return []
    try:
        client = OpenAI(
            api_key=os.getenv("XAI_API_KEY"),
            base_url="https://api.x.ai/v1",
        )
        models = client.models.list()
        model_ids = [m.id for m in models.data]
        print("Real xAI models from API:")
        return model_ids
    except Exception as e:
        print(f"Error listing models: {e}")
        return []


# Update init to use DEFAULT_MODEL from .env
# End of Genkit mock flows/actions for RAG conversational app
# Enhanced for multi-PDF citations , conflict handling , and dynamic models (list/hot swap).






