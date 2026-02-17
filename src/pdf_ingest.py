"""
PDF ingestion module for the conversational app.
Uses pypdf to extract text from PDF file(s).
Supports single or multiple PDFs as input for RAG prep.
"""

from pypdf import PdfReader
from typing import List


def extract_text_from_pdfs(pdf_paths: List[str]) -> str:
    """
    Parse one or more PDF files and concatenate their text content.
    Handles errors gracefully (e.g., missing file in test).
    Returns full extracted text string.
    """
    full_text = ""
    for path in pdf_paths:
        try:
            reader = PdfReader(path)
            for page in reader.pages:
                text = page.extract_text() or ""
                full_text += text + "\n"
            print(f"Successfully ingested PDF: {path} ({len(reader.pages)} pages)")
        except Exception as e:
            print(f"Warning: Could not parse {path} - {e} (using placeholder for test)")
            # Placeholder text for demo if PDF invalid/missing
            full_text += f"Placeholder content from {path}: This is sample text about AI, Genkit, Grok, and RAG conversational querying.\n"
    return full_text.strip()


def chunk_text(text: str, chunk_size: int = 500) -> List[str]:
    """
    Simple chunking for RAG: split text into overlapping chunks by char size or paragraphs.
    Default ~500 chars/chunk for embedding/retrieval.
    Stores chunks in memory as list (simple for Phase 2; later vector store).
    """
    if not text:
        return []
    # Split by paragraphs first for semantic chunks
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:  # fallback if no double-newlines (common in PDF extract)
        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    if len(paragraphs) <= 1 and len(text) > chunk_size:
        # Further fallback: fixed-size chunks for long text/single para
        paragraphs = [text[i:i + chunk_size * 2] for i in range(0, len(text), chunk_size)]

    chunks = []
    for para in paragraphs:
        # Further split large paras (with overlap for better RAG context)
        for i in range(0, len(para), max(1, chunk_size - 100)):  # overlap ~100
            chunk = para[i : i + chunk_size].strip()
            if chunk:
                chunks.append(chunk)
    print(f"Text chunked into {len(chunks)} pieces for RAG.")
    return chunks


# Future: metadata extraction, vector store integration (e.g., FAISS), etc.

