"""
Arize Phoenix OpenTelemetry tracing + LLM-as-a-Judge starter recipe.

Install: pip install arize-phoenix arize-phoenix-otel openinference-instrumentation-openai openai
Run:
  1. Launch local collector UI:  python -m phoenix.server.main serve
  2. Run traced eval script:     OPENAI_API_KEY=... python examples/phoenix/trace_eval.py
"""

from __future__ import annotations

import os
from phoenix.otel import register


def setup_phoenix_tracing(project_name: str = "agentic-soc-evals"):
    """Register OpenTelemetry tracer provider pointing to local/hosted Phoenix."""
    endpoint = os.getenv("PHOENIX_COLLECTOR_ENDPOINT", "http://localhost:6006/v1/traces")
    return register(project_name=project_name, endpoint=endpoint)


def run_traced_triage(alert_text: str) -> str:
    """Instrument an OpenAI call so every prompt, span, and latency is captured in Phoenix."""
    from openai import OpenAI
    from openinference.instrumentation.openai import OpenAIInstrumentor

    tracer_provider = setup_phoenix_tracing()
    OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)

    client = OpenAI()
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": "You are a Tier 1 SOC analyst. Classify the alert as incident or false_positive with a 1-line rationale.",
            },
            {"role": "user", "content": alert_text},
        ],
    )
    return resp.choices[0].message.content or ""


if __name__ == "__main__":
    sample = "14 failed SSH logins from 192.168.1.50 targeting admin followed by a successful login."
    print(run_traced_triage(sample))
