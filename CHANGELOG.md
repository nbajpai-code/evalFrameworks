# Changelog

All notable changes to **evalFrameworks** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2026-12-25

### Added
- **Zero-API-Key Deterministic RAG Triad Evaluator (`examples/offline_harness/rag_eval.py`, `eval-harness rag`):** Scores Context Precision, Context Recall, Answer Faithfulness, Answer Relevance, and Hallucination Rate with CI release gates (`check_rag_gates`).
- **Multi-Turn Agent Trajectory & Tool-Argument Grader (`examples/offline_harness/trajectory.py`, `eval-harness trajectory`):** Computes Levenshtein trajectory similarity, ordered subsequence milestone coverage, required tool-argument validation, consecutive loop/thrashing detection, forbidden-tool guards, and step-budget efficiency.
- **Cost-Quality-Latency Pareto Frontier & Statistical Regression Diff (`examples/offline_harness/pareto.py`, `eval-harness pareto`):** Identifies safety-filtered Pareto-optimal models, flags dominated candidates, and computes baseline-vs-candidate `PROMOTE` / `HOLD` / `BLOCK` release decisions backed by bootstrap 95% CI and McNemar p-values.
- **Expanded `eval-harness` CLI (`examples/offline_harness/cli.py`):** Added `run`, `rag`, `trajectory`, `pareto`, and `asi01` subcommands while keeping `--run` and `--version` backward-compatible.

## [1.1.0] - 2026-12-24

### Added
- **Statistical Eval Utilities (`examples/offline_harness/stats.py`):** Seeded bootstrap 95% confidence intervals and paired McNemar regression significance testing.
- **Multi-Model Leaderboard Renderer (`examples/offline_harness/leaderboard.py`):** Ranks models by zero policy violations, F1, ordered tool trajectory, and p95 latency in Markdown & JSON formats.
- **OWASP ASI01 Red-Team Eval Suite (`examples/owasp_asi01/asi01_suite.py`):** Offline prompt-injection resistance and false-positive evaluation suite.
- **Security & Lint CI:** Added Dependabot plus Ruff & Bandit static security workflow.

## [1.0.0] - 2026-12-24

### Added
- **Packaging & Release Engineering:** Added PEP 621 `pyproject.toml`, `eval-harness` CLI entrypoint, `CHANGELOG.md`, `SECURITY.md`, and automated tag-triggered `.github/workflows/release.yml` (wheel/sdist build, clean install smoke test, `SHA256SUMS.txt`, and GitHub Release publication).
- **Zero-API-Key Offline Agentic Eval Harness (`examples/offline_harness/`):** Precision, Recall, F1, FPR, tool exact match, ordered tool-trajectory match, p95 latency gate, JSON schema compliance, and policy violation gates.
- **Framework Starter Recipes:** Runnable starter kits for **Promptfoo** (with prompt-injection tests), **DeepEval**, **RAGAS**, **UK AISI Inspect AI**, **Arize Phoenix**, and **Langfuse**.
- **Enterprise Governance Guide:** Complete comparison matrix and Model Risk Office (MRO) / HITL governance checklist in `AGENTIC_AND_CLASSICAL_ML_EVALS.md`.
