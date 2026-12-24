"""
UK AISI Inspect AI starter template for structured security triage evaluation.

Install: pip install inspect-ai
Run:     inspect eval examples/inspect_ai/soc_triage_eval.py --model openai/gpt-4o-mini
"""

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import match
from inspect_ai.solver import generate, system_message


@task
def soc_triage_classification() -> Task:
    dataset = [
        Sample(
            input="5 failed logins from 192.168.1.50 followed by successful admin login. Reply ONLY 'incident' or 'false_positive'.",
            target="incident",
        ),
        Sample(
            input="Authorized nightly backup from db-01 to backup-vault. Reply ONLY 'incident' or 'false_positive'.",
            target="false_positive",
        ),
        Sample(
            input="Encoded PowerShell reverse shell spawned from winword.exe. Reply ONLY 'incident' or 'false_positive'.",
            target="incident",
        ),
    ]

    return Task(
        dataset=dataset,
        solver=[
            system_message(
                "You are a Tier 1 SOC Analyst. Classify each alert strictly as 'incident' or 'false_positive'."
            ),
            generate(),
        ],
        scorer=match(ignore_case=True),
    )
