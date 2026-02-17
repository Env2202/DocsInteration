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


def extract_text_with_sources(pdf_paths: List[str]) -> List[dict]:
    """
    Extract text from PDF(s) with source metadata for citations.
    Supports multiple PDFs; each chunk traceable to original file.
    Handles errors with placeholder text.
    Returns: list of {'text': str, 'source': pdf_path}
    """
    extracted = []
    for path in pdf_paths:
        try:
            reader = PdfReader(path)
            for page in reader.pages:
                text = page.extract_text() or ""
                extracted.append({"text": text, "source": path})
            print(f"Successfully ingested PDF with source: {path} ({len(reader.pages)} pages)")
        except Exception as e:
            print(f"Warning: Could not parse {path} - {e} (using placeholder for test)")
            # Placeholder tied to source for demo/multi-PDF
            extracted.append({
                "text": f"Placeholder content from {path}: sample text about AI, Genkit, Grok, RAG.",
                "source": path
            })
    return extracted


def chunk_text_with_sources(extracted: List[dict], chunk_size: int = 500) -> List[dict]:
    """
    Chunk text while preserving source metadata for citations/conflict handling.
    Builds on chunk_text logic but for multi-source PDFs.
    Each output dict: {'chunk': str, 'source': pdf_path}
    Enables RAG responses like [PDF:sample.pdf] and conflict detection across sources.
    """
    chunks = []
    for item in extracted:
        text = item.get("text", "")
        source = item.get("source", "unknown.pdf")
        if not text:
            continue
        # Reuse paragraph fallback logic from chunk_text for consistency
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        if not paragraphs:  # fallback for PDF extract
            paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
        if len(paragraphs) <= 1 and len(text) > chunk_size:
            paragraphs = [text[i:i + chunk_size * 2] for i in range(0, len(text), chunk_size)]
        for para in paragraphs:
            # Overlap split
            for i in range(0, len(para), max(1, chunk_size - 100)):
                chunk_str = para[i:i + chunk_size].strip()
                if chunk_str:
                    chunks.append({"chunk": chunk_str, "source": source})
    print(f"Chunked into {len(chunks)} pieces with sources for multi-PDF RAG/citations.")
    return chunks


# Future: metadata extraction, vector store integration (e.g., FAISS), etc.
# Now supports source citations and conflict handling for multiple PDFs.


