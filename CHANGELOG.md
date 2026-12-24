# Changelog

All notable changes to **evalFrameworks** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-24

### Added
- **Packaging & Release Engineering:** Added PEP 621 `pyproject.toml`, `eval-harness` CLI entrypoint, `CHANGELOG.md`, `SECURITY.md`, and automated tag-triggered `.github/workflows/release.yml` (wheel/sdist build, clean install smoke test, `SHA256SUMS.txt`, and GitHub Release publication).
- **Zero-API-Key Offline Agentic Eval Harness (`examples/offline_harness/`):** Precision, Recall, F1, FPR, tool exact match, ordered tool-trajectory match, p95 latency gate, JSON schema compliance, and policy violation gates.
- **Framework Starter Recipes:** Runnable starter kits for **Promptfoo** (with prompt-injection tests), **DeepEval**, **RAGAS**, **UK AISI Inspect AI**, **Arize Phoenix**, and **Langfuse**.
- **Enterprise Governance Guide:** Complete comparison matrix and Model Risk Office (MRO) / HITL governance checklist in `AGENTIC_AND_CLASSICAL_ML_EVALS.md`.
