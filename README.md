<div align="center">

# 📏 AI & Agentic Evaluation Frameworks

**A structured engineering handbook, comparison matrix, and enterprise governance guide for evaluating Agentic AI, LLMs, and Classical ML systems**

[![CI](https://github.com/nbajpai-code/evalFrameworks/actions/workflows/ci.yml/badge.svg)](https://github.com/nbajpai-code/evalFrameworks/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/nbajpai-code/evalFrameworks?style=flat-square&color=blue)](https://github.com/nbajpai-code/evalFrameworks/releases)
[![Focus: Agentic & Classical ML](https://img.shields.io/badge/Focus-Agentic%20AI%20%26%20Classical%20ML-7aa2f7?style=flat-square)](AGENTIC_AND_CLASSICAL_ML_EVALS.md)
[![Governance: MRO & HITL](https://img.shields.io/badge/Enterprise-MRO%20%26%20HITL%20Governance-bb9af7?style=flat-square)](#-enterprise-ai-governance--mro-checklist)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen?style=flat-square)](CONTRIBUTING.md)

</div>

---

## Why This Repo?

Evaluating autonomous, tool-calling AI agents is fundamentally different from evaluating supervised ML models:
- **Classical ML** asks: *Did the model generalize on held-out static data (F1, AUC, RMSE, drift)?*
- **Agentic AI** asks: *Did the agent pick the right tool, follow policy boundaries, recover from errors, avoid hallucinations, and escalate cleanly to a human?*

This repository bridges **proof-of-concept AI prototypes** and **auditable, production-governed AI systems** across 4 pillars:
1. **Agentic AI & LLM Evaluation Toolchains**
2. **Classical ML & MLOps Observability**
3. **Top-Tier Academic Benchmarks & Research (arXiv, ACM, IEEE)**
4. **Enterprise AI Governance & Model Risk Office (MRO) Compliance**

> 👉 **Full Deep-Dive Guide:** Read **[`AGENTIC_AND_CLASSICAL_ML_EVALS.md`](AGENTIC_AND_CLASSICAL_ML_EVALS.md)** for complete links, papers, and lab references.

---

## 🧭 Which Evaluation Stack Do You Need?

```mermaid
flowchart LR
    Start(["What are you evaluating?"]) --> A{"System Type"}
    A -- "Prompts / RAG / Safety" --> R["Promptfoo · RAGAS · DeepEval"]
    A -- "Multi-Agent / Tool Calling" --> M["LangSmith · TruLens · DeepEval<br/>+ SWE-bench / GAIA / WebArena"]
    A -- "Classical Tabular / CV ML" --> C["MLflow · Evidently AI · Deepchecks<br/>+ Great Expectations"]
    A -- "Regulated Enterprise / FinServ" --> E["Runtime Policy Guardrails<br/>+ Trace Observability + HITL + MRO"]
```

---

## 📊 Master Framework Comparison Matrix

### 1. Agentic AI & LLM Evaluation Frameworks

| Framework | Primary Focus | Best Used For | Open Source |
| :--- | :--- | :--- | :---: |
| **[Promptfoo](https://github.com/promptfoo/promptfoo)** | Prompt & red-team evals | CI/CD prompt regression testing, security red-teaming, side-by-side model matrix | ✅ |
| **[DeepEval](https://github.com/confident-ai/deepeval)** | Pytest-style LLM unit tests | Hallucination, faithfulness, tool-correctness & agent task-completion metrics in Python | ✅ |
| **[RAGAS](https://github.com/explodinggradients/ragas)** | RAG pipeline evaluation | Context precision/recall, faithfulness, and reference-free RAG scoring | ✅ |
| **[TruLens](https://github.com/truera/trulens)** | Tracing + feedback functions | RAG Triad (groundedness, relevance) and step-level agent trace inspection | ✅ |
| **[LangSmith](https://smith.langchain.com/)** | LangChain/LangGraph traces | Production trace debugging, dataset curation, online & offline agent evals | Hosted / Freemium |
| **[OpenAI Evals](https://github.com/openai/evals)** | Custom model benchmarks | Standardized YAML/Python evaluation suites across model versions | ✅ |
| **[Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai)** | Agent & safety benchmarks | UK AISI open-source framework for sandboxed agent, tool-use, and cyber/safety evals | ✅ |
| **[Arize Phoenix](https://github.com/Arize-ai/phoenix)** | OpenTelemetry LLM tracing | Self-hostable trace inspection, span-level agent debugging, and LLM-as-a-Judge evals | ✅ |
| **[Langfuse](https://github.com/langfuse/langfuse)** | Observability + datasets | Open-source tracing, prompt versioning, human annotation queues, and online evals | ✅ |
| **[Braintrust](https://www.braintrust.dev/)** | CI evals + scoring UI | Side-by-side experiment diffs, prompt playgrounds, and production log-to-eval loops | Hosted / Freemium |

### 2. Classical ML & MLOps Observability

| Framework | Primary Focus | Best Used For | Open Source |
| :--- | :--- | :--- | :---: |
| **[MLflow](https://mlflow.org/)** | Experiment & model lifecycle | Metric logging, model registry, and `mlflow.evaluate()` across ML & LLMs | ✅ |
| **[Evidently AI](https://github.com/evidentlyai/evidently)** | Data & model drift | Production monitoring dashboards for tabular, text, and embedding drift | ✅ |
| **[Deepchecks](https://github.com/deepchecks/deepchecks)** | Data & model validation | Automated pre-release integrity checks (leakage, splits, performance bias) | ✅ |
| **[Weights & Biases](https://wandb.ai/)** | Experiment tracking + Weave | Training telemetry, sweeps, and LLM trace evaluation | Hosted / Free Tier |
| **[Great Expectations](https://greatexpectations.io/)** | Data quality contracts | Schema, null-rate, and distribution assertions before training/inference | ✅ |

---

## 🏆 Standard Agent Benchmarks

| Benchmark | Domain | What It Measures |
| :--- | :--- | :--- |
| **SWE-bench** | Software Engineering | Resolving real-world GitHub issues in open-source Python repositories |
| **WebArena** | Browser / Web Agents | End-to-end multi-step task execution across live self-hosted web apps |
| **GAIA** | General AI Assistants | Multi-step real-world reasoning requiring web search, code, and tool use |
| **AgentBench** | Multi-Environment Agents | LLM-as-Agent performance across OS, DB, KG, Web, and game environments |
| **CyberSecEval / HarmBench** | AI Security & Red-Teaming | Prompt injection, insecure code generation, jailbreak resistance, and cyber abuse risks |

---

## ⚡ Quickstart Evaluation Recipes

Runnable templates live under [`examples/`](examples/) — including a **zero-API-key offline evaluation harness** tested in CI:

```bash
# Run the deterministic offline agent eval harness + release gates (no API key needed)
python3 examples/offline_harness/eval_harness.py
PYTHONPATH=. pytest -v

# Or use the unified eval-harness CLI (zero API keys):
python3 -m examples.offline_harness.cli rag
python3 -m examples.offline_harness.cli trajectory
python3 -m examples.offline_harness.cli pareto --format markdown
python3 -m examples.offline_harness.cli judge-check
python3 -m examples.offline_harness.cli redteam
python3 -m examples.offline_harness.cli report --format junit
```

| Recipe | Framework | Path |
| :--- | :--- | :--- |
| **Offline CI Release Gates** | Pure Python + Pytest | [`examples/offline_harness/eval_harness.py`](examples/offline_harness/eval_harness.py) |
| **Zero-API-Key RAG Triad Evaluator** | Pure Python (stdlib) | [`examples/offline_harness/rag_eval.py`](examples/offline_harness/rag_eval.py) |
| **Multi-Turn Trajectory & Loop Grader** | Pure Python (stdlib) | [`examples/offline_harness/trajectory.py`](examples/offline_harness/trajectory.py) |
| **Cost-Quality-Latency Pareto & Diff** | Pure Python (stdlib) | [`examples/offline_harness/pareto.py`](examples/offline_harness/pareto.py) |
| **LLM-as-a-Judge Calibration & Bias** | Pure Python (stdlib) | [`examples/offline_harness/judge_calibration.py`](examples/offline_harness/judge_calibration.py) |
| **JUnit XML / SARIF 2.1.0 CI Reporters** | Pure Python (stdlib) | [`examples/offline_harness/reporters.py`](examples/offline_harness/reporters.py) |
| **OWASP ASI01/02/03/09 Red-Team Suite** | Pure Python (stdlib) | [`examples/owasp_asi01/agentic_redteam.py`](examples/owasp_asi01/agentic_redteam.py) |
| **Prompt & Red-Team CI** | Promptfoo | [`examples/promptfoo/promptfooconfig.yaml`](examples/promptfoo/promptfooconfig.yaml) |
| **Groundedness & Tool Eval** | DeepEval | [`examples/deepeval/test_agent_eval.py`](examples/deepeval/test_agent_eval.py) |
| **RAG Triad Scoring** | RAGAS | [`examples/ragas/eval_rag.py`](examples/ragas/eval_rag.py) |
| **Sandboxed Agent Triage Eval** | UK AISI Inspect AI | [`examples/inspect_ai/soc_triage_eval.py`](examples/inspect_ai/soc_triage_eval.py) |
| **OTel Span Tracing & Eval** | Arize Phoenix | [`examples/phoenix/trace_eval.py`](examples/phoenix/trace_eval.py) |
| **Trace + Online Score Logging** | Langfuse | [`examples/langfuse/trace_eval.py`](examples/langfuse/trace_eval.py) |

> 🔗 **See it in action on a real multi-agent system:** Check out [`agenticSOC`](https://github.com/nbajpai-code/agenticSOC) for a LangGraph multi-agent SOC pipeline benchmarked with precision/recall/MITRE evals.

### Option A: Promptfoo CI Eval (Zero Python Boilerplate)
```bash
npx promptfoo@latest eval -c examples/promptfoo/promptfooconfig.yaml
npx promptfoo@latest view
```

### Option B: DeepEval Pytest Check for an Agent / RAG Output
```python
from deepeval import assert_test
from deepeval.metrics import FaithfulnessMetric
from deepeval.test_case import LLMTestCase

def test_soc_triage_grounded():
    test_case = LLMTestCase(
        input="Classify failed logins from 192.168.1.50 targeting admin.",
        actual_output="Incident: 5 failed logins followed by success from malicious IP 192.168.1.50.",
        retrieval_context=[
            "SIEM: 5 failed auth events + 1 success for user admin from 192.168.1.50",
            "ThreatIntel: 192.168.1.50 flagged as known brute-force source",
        ],
    )
    assert_test(test_case, [FaithfulnessMetric(threshold=0.8)])
```

---

## 🏛️ Enterprise AI Governance & MRO Checklist

Moving agentic systems into financial services, healthcare, or regulated enterprise environments requires shifting from *static pre-deployment validation* to *continuous runtime governance*:

- [ ] **Policy-Bound Tool Controls:** Enforce deterministic allowlists, parameter validation, and rate limits outside the LLM prompt.
- [ ] **Full Reasoning & Tool Traceability:** Log inputs, intermediate thoughts/tool calls, retrieved context, and final outputs for Model Risk Office (MRO) audits.
- [ ] **Human-in-the-Loop (HITL) Escalation Metrics:** Measure hand-off accuracy, override rates, and latency for high-impact actions.
- [ ] **Continuous Red-Teaming & Regression Evals:** Run automated prompt-injection, jailbreak, and data-exfiltration suites on every model or prompt change.

---

## 🤝 Contributing

Want to add a framework, benchmark, academic paper, or runnable eval recipe?
1. Open an [Issue](https://github.com/nbajpai-code/evalFrameworks/issues) or submit a Pull Request.
2. Add new tools to both the comparison matrix in `README.md` and the detailed taxonomy in [`AGENTIC_AND_CLASSICAL_ML_EVALS.md`](AGENTIC_AND_CLASSICAL_ML_EVALS.md).
3. Include a brief 1-line note on *when to pick it* over alternatives.
