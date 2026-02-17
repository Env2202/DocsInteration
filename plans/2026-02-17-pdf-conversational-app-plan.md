# Implementation Plan for Conversational PDF Interaction Application

## Date
2026-02-17

## Overview
Create a conversational application that allows users to interact with information from PDF file(s) using only natural language. 
Technology stack: Python with Google Genkit. 
Genkit will connect to Grok (xAI's model), but the connection should be mocked when using the `-test` flag for development/testing purposes.
The app will support RAG (Retrieval-Augmented Generation) pattern to query PDF content conversationally via CLI.

To integrate real xAI Grok (without --test):
- Get API key from console.x.ai.
- `export XAI_API_KEY=your_key` (manual, secure).
- Run `python app.py --pdf data/sample.pdf` (uses OpenAI compat client at api.x.ai/v1 , model=grok-beta , RAG prompt).
- See README.md for full steps; manual integ tests only (no auto/CI run).

Based on research:
- Google Genkit (though primarily JS/TS native, Python bindings/integration via `genkit-py` or equivalent google-genkit packages assumed available in this env; alternatively bridge with google-generativeai for model, but adhere to Genkit flows/plugins).
- For PDF: use `pypdf` for parsing.
- RAG components: text extraction, chunking, simple embedding (mock or via Genkit), retrieval, Genkit flows for chat.
- Grok: mocked custom; real via openai lib (base_url https://api.x.ai/v1 , XAI_API_KEY env).
- No internet assumed for mocks; real requires key.
- Project will be CLI-based for simplicity: e.g., `python app.py --pdf file.pdf --test` for conversational loop.

## Implementation Phases
The development will be broken into 3 phases to ensure incremental progress, with clear acceptance criteria (AC) for each. 
All ACs in a phase must be verified (e.g., via manual test, run commands) before proceeding to the next phase. 
Use todo list to track.

### Phase 1: Project Setup and Basic Structure
**Goal:** Establish Python project, dependencies, and Genkit initialization with mock support.

**Tasks:**
- Create directory structure: plans/, src/, tests/, data/ (for sample PDFs).
- Set up requirements.txt with: genkit (or google-genkit), pypdf, etc.
- Implement basic CLI parser with argparse, supporting -test flag.
- Initialize Genkit app/config, with conditional mock for Grok plugin (e.g., if test: use mock_model else grok_model).
- Add basic run script that prints usage/help.

**Acceptance Criteria:**
- [ ] `pip install -r requirements.txt` succeeds (no errors).
- [ ] Directory structure created as planned.
- [ ] `python app.py --help` shows CLI options including --pdf and --test.
- [ ] With --test, app starts without real API calls (mocked Genkit flow).
- [ ] Basic Genkit flow defined and executable (e.g., simple echo test).
- All verified via terminal runs; no code printing yet.

### Phase 2: PDF Parsing and Data Ingestion
**Goal:** Enable loading and processing of PDF files to extract text for querying.

**Tasks:**
- Integrate pypdf to parse PDF(s) (support single/multiple files).
- Implement text chunking for RAG (e.g., by paragraphs/pages).
- Store extracted chunks in memory (or simple vector store mock, like list/dict for similarity - use cosine if embeddings via Genkit).
- Genkit plugin for retriever: input PDF path, output chunks.
- Update CLI to accept PDF paths, ingest on startup, with --test ensuring no external deps.

**Acceptance Criteria:**
- [ ] Can ingest sample PDF (provide/create test PDF) and extract text correctly (printable).
- [ ] Chunking produces >1 chunks for multi-page PDF.
- [ ] `python app.py --pdf sample.pdf --test` runs ingestion without errors.
- [ ] Retriever function (Genkit action) returns relevant chunks for keyword query.
- [ ] Tests in tests/ pass for parsing (unit tests for PDF loader).
- Verify all before Phase 3; check with terminal/cmds.

### Phase 3: Conversational RAG Interface with Genkit and Grok Mock
**Goal:** Full conversational app using natural language, powered by Genkit flows, mocking Grok.

**Tasks:**
- Define Genkit flow for chat: user query -> retrieve from PDF chunks -> prompt to model -> response.
- Implement Grok mock: when --test, return predefined or rule-based responses based on retrieved context.
- Build interactive CLI loop (e.g., input> query, output response) using natural lang only.
- Handle conversation history simply.
- Add error handling, e.g., for no PDF.

**Acceptance Criteria:**
- [ ] `python app.py --pdf sample.pdf --test` enters chat mode.
- [ ] User can ask natural lang questions (e.g., "What is the main topic?") and get response based on PDF content (mocked).
- [ ] Mock flag works: no real Grok calls, verifiable by logs/no network.
- [ ] Responses incorporate retrieved PDF info (basic RAG).
- [ ] End-to-end test: conversation persists context for 2-3 turns.
- [ ] Run basic tests; app functional.
- Only after all, proceed to code enhancements if approved.

## Next Steps
- After user approval of plan, proceed to implement phases sequentially, using todo_write to track per-phase tasks.
- Ensure compliance: no code print until approve; use search_replace for code edits, run_terminal_cmd for tests/setup.
- Future: add embeddings if Genkit supports in Python.

This plan ensures phased, verifiable progress.