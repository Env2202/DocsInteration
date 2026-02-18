# Conversational PDF Application

A CLI app to interact with PDF file(s) content using natural language only. Built with Python and Google Genkit (Grok connection mocked via `--test` flag for safe dev).

Supports RAG-like querying: ingest PDF(s), ask questions conversationally (e.g., "Summarize the key points?").

See [plans/2026-02-17-pdf-conversational-app-plan.md](plans/2026-02-17-pdf-conversational-app-plan.md) for implementation details.

## Setup Instructions

**Important: Always use a separate Python virtual environment (venv) for this program** to isolate dependencies and avoid conflicts with system Python or other projects.

1. Create and activate a dedicated venv (run these manually once):
   ```
   python3 -m venv venv
   ```
   - On Linux/macOS: `source venv/bin/activate`
   - On Windows: `venv\Scripts\activate`

2. Install dependencies (use Makefile for ease, or manual):
   ```
   pip install -r requirements.txt
   ```

This ensures clean runs, especially for Genkit mocks, PDF parsing with pypdf, etc. Deactivate with `deactivate` when done.

## Usage

**Always activate the separate venv first** (see Setup) to run. Makefile simplifies commands (no individual pip/python needed).

- `make run-chat PDF=data/sample.pdf` : Run in --test mode and enter conversational chat (ingests PDF, interactive natural lang queries via Genkit/Grok mock).
- `make install` : Install deps in venv.
- `make clean` : Remove venv/temp files.
- Alternative: `make run-test PDF=data/sample.pdf` or direct `python app.py --pdf data/sample.pdf --test` (venv active).

Example chat: ask "What is the main topic?" - responses based only on PDF content.

For production (non-mock, requires Grok/xAI API keys): omit `--test` and set env vars as needed.

## xAI Grok Integration (for Real API Testing)

To test without `--test` flag (uses real Grok via Genkit flows/RAG , key from .env):

1. Sign up for xAI API access at [console.x.ai](https://console.x.ai) (free tier available; get API key).
2. Copy sample and set key (manual , secure; .env ignored by git):
   ```
   cp .env_sample .env
   # Edit .env and replace mock value with real key: XAI_API_KEY=your_xai_api_key_here
   ```
3. Re-install/update deps if needed: `make install` (includes openai + dotenv packages).
4. Run without flag: `make run-chat PDF=data/sample.pdf` or `python app.py --pdf data/sample.pdf` (no --test).
   - Code auto-loads .env via python-dotenv ; uses real call (model="grok-beta" , OpenAI compat at api.x.ai/v1 , PDF RAG prompt).
   - Responses include citations; errors if key missing (see logs).

**Note:** Real calls consume API credits/rate limits. Always prefer --test for dev. See src/genkit_mock.py for impl (.env load at startup).

## Development

- Phases per plan doc.
- Tests in `tests/`, src in `src/`.
- Always run with `--test` during dev to mock Grok/Genkit (real only in manual integ tests).

## Requirements
- Python 3.11+
- See requirements.txt
- xAI API key for non-mock (manual setup above)
