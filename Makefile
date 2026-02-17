# Makefile for Conversational PDF App
# Simplifies commands: no need to run pip/python individually.
# See README.md for venv setup (always use separate venv!).

.PHONY: help venv install run-test run-chat clean test-manual

help:
	@echo "Usage:"
	@echo "  make venv          - Create venv (then activate manually per README)"
	@echo "  make install       - Install deps (activate venv first)"
	@echo "  make run-test PDF=path/to/file.pdf - Run app in --test mock mode with PDF"
	@echo "  make run-chat PDF=path/to/file.pdf - Alias for run-test: enters conversational chat mode"
	@echo "  make test-manual   - Run manual-only integ test for real Grok (set XAI_API_KEY first; see README)"
	@echo "  make clean         - Clean temp/venv files"
	@echo "  make help          - Show this"

# Note: auto tests (e.g., unittest test_*.py) skip integration_grok.py (manual only)
# To avoid real API/key in CI/dev.

# Create venv (user must activate separately as detailed in README)
venv:
	python3 -m venv venv
	@echo "Venv created. IMPORTANT: Activate it now:"
	@echo "  source venv/bin/activate (Linux/macOS)"
	@echo "  venv\\Scripts\\activate (Windows)"
	@echo "Then run 'make install'"

# Install in current env (assumes venv active)
install:
	pip install -r requirements.txt
	@echo "Deps installed. Run with 'make run-test PDF=...'"

# Run app in test/mock mode (Grok/Genkit mocked; PDF required)
run-test:
ifndef PDF
	$(error PDF is required, e.g., make run-test PDF=data/sample.pdf)
endif
	python app.py --pdf $(PDF) --test

# Alias for easy chat: users don't run python/pip directly
run-chat: run-test
	@echo "Chat mode active - interact via natural language as shown in README"

# Manual integration test for real Grok (skips if no XAI_API_KEY; see README)
# Run only manually: make test-manual
test-manual:
	python -m unittest tests.test_integration_grok -v

# Clean up (safe; doesn't delete PDFs/src)
clean:
	rm -rf venv
	rm -rf __pycache__ src/__pycache__ tests/__pycache__
	find . -name '*.pyc' -delete
	@echo "Cleaned. Recreate venv next per README."
