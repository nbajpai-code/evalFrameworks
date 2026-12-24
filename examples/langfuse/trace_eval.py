"""
Langfuse trace instrumentation + programmatic online evaluation score recipe.

Install: pip install langfuse openai
Run:
  LANGFUSE_PUBLIC_KEY=... LANGFUSE_SECRET_KEY=... OPENAI_API_KEY=... \
    python examples/langfuse/trace_eval.py
"""

from __future__ import annotations

import json
import os
from langfuse import Langfuse
from langfuse.decorators import langfuse_context, observe


@observe(name="soc_triage_agent")
def triage_alert(alert_text: str) -> dict:
    """Run a traced triage classification and log programmatic eval scores to Langfuse."""
    from openai import OpenAI

    client = OpenAI()
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": 'Return JSON {"decision": "incident"|"false_positive", "severity": "low"|"medium"|"high"|"critical", "rationale": "..."}',
            },
            {"role": "user", "content": alert_text},
        ],
    )
    payload = json.loads(resp.choices[0].message.content or "{}")

    # Deterministic online guardrail score attached directly to the trace
    schema_ok = int(all(k in payload for k in ("decision", "severity", "rationale")))
    langfuse_context.score_current_trace(
        name="schema_compliance",
        value=schema_ok,
        comment="Required triage keys present" if schema_ok else "Missing required JSON keys",
    )
    return payload


if __name__ == "__main__":
    sample = "Outbound C2 beacon detected from web-03 to malicious IP 203.0.113.77."
    result = triage_alert(sample)
    print(json.dumps(result, indent=2))
    Langfuse().flush()
