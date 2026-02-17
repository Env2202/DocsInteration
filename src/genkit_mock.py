"""
Mock implementation for Google Genkit in Python.
This bridges Genkit concepts (flows, actions, plugins) for RAG/chat.
Grok (xAI) connection is mocked here; real plugin would use xAI API under Genkit.
Used for test mode (--test flag) to avoid external calls.
"""

from typing import List
from src.pdf_ingest import extract_text_from_pdfs, chunk_text


def init_genkit(use_mock=True):
    """
    Initialize Genkit config/flow.
    If use_mock=True (from --test), sets up mock model instead of Grok.
    Exposes retriever for RAG.
    """
    config = {
        "framework": "genkit",
        "model": "grok-mock" if use_mock else "grok-xai",
        "flows": ["echo_test", "rag_chat", "rag_chat_flow"],  # Full RAG conversational flow
        "actions": ["retrieve_chunks_from_pdfs"],  # Mock Genkit actions/plugins
        "mock_mode": use_mock,
    }
    if use_mock:
        print("Genkit initialized with MOCK Grok model (no real API).")
    else:
        print("Genkit initialized with real Grok (ensure API keys).")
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


# End of Genkit mock flows/actions for RAG conversational app




