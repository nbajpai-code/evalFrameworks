# Changelog

All notable changes to **evalFrameworks** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.5.0] - 2026-12-25

### Added
- **Sentence-Level Hallucination & Citation Grounding Verifier (`examples/offline_harness/grounding.py`, #24, #27):** Offline claim-to-passage faithfulness scoring, numeric verification, unsupported-claim flagging, and SHA-256 report digest.
- **Multi-Turn Conversational Memory & Constraint Retention Grader (`examples/offline_harness/multiturn.py`, #25, #28):** Scores fact recall, negative-constraint adherence, and longitudinal memory decay slope across multi-turn agent dialogues.

## [1.4.0] - 2026-12-25

### Added
- **Agent Tool-Use & Function-Calling Accuracy Grader (`examples/offline_harness/tool_eval.py`, #21):** Zero-API-key evaluator scoring tool-selection precision/recall/F1, exact argument accuracy, redundant-call efficiency, hallucinated-tool penalties, and SHA-256 attestations.
- **Longitudinal Eval Regression & Statistical Drift Detector (`examples/offline_harness/drift.py`, #22):** Two-proportion z-test comparison between baseline and candidate eval runs across categories with regression gate verdicts and SHA-256 digests.

## [1.3.0] - 2026-12-25

### Added
- **LLM-as-a-Judge Calibration & Inter-Rater Agreement (`examples/offline_harness/judge_calibration.py`, `eval-harness judge-check`):** Computes Cohen's Kappa with Landis-Koch interpretation, tie-adjusted Spearman rank correlation, and pairwise A/B swap position-bias detection (primacy/recency flips) with calibration release gates.
- **Native CI Reporters (`examples/offline_harness/reporters.py`, `eval-harness report --format junit|markdown|sarif`):** Exports evaluation runs and failed release gates as standard JUnit XML, GitHub Actions Step Summary Markdown, and SARIF 2.1.0 JSON for GitHub Code Scanning.
- **Expanded OWASP Agentic Red-Team Suite (`examples/owasp_asi01/agentic_redteam.py`, `eval-harness redteam`):** Zero-API-key multi-category evaluation across **ASI01** (Goal Hijack), **ASI02** (Tool Misuse / SSRF / Path Traversal), **ASI03** (Secret & Credential Leakage), and **ASI09** (Human-Agent Trust Exploitation) with a SHA-256 MRO governance attestation.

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
