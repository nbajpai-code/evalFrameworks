# Contributing to `evalFrameworks`

Contributions are very welcome — whether it is a new evaluation framework, benchmark, academic paper, governance checklist item, or runnable starter recipe.

## How to Contribute

1. Fork the repository and create a topic branch (`git checkout -b feat/add-framework-xyz`).
2. Add your changes:
   - **New Framework / Benchmark:** Update both the comparison matrix in `README.md` and the detailed entry in `AGENTIC_AND_CLASSICAL_ML_EVALS.md` with a concise note on *when to pick it*.
   - **New Runnable Recipe:** Add a minimal, documented example under `examples/<framework>/` and include unit tests under `tests/` if it runs offline.
3. Run the offline test suite before opening a PR:
   ```bash
   PYTHONPATH=. pytest -v
   ```
4. Open a Pull Request describing what you added and why it helps AI/ML engineers.

## Quality Guidelines
- Keep descriptions objective and engineering-focused (no marketing copy).
- Verify all links are public and active.
- Never commit API keys or secrets.
