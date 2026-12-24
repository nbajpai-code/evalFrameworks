"""
RAGAS starter template for reference-free RAG pipeline evaluation.

Install: pip install ragas datasets
Run:     OPENAI_API_KEY=... python examples/ragas/eval_rag.py
"""

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import answer_relevancy, context_precision, faithfulness


def run_rag_eval():
    samples = {
        "question": [
            "Which MITRE ATT&CK technique corresponds to repeated failed SSH logins?"
        ],
        "answer": [
            "Repeated failed SSH logins map to MITRE ATT&CK T1110 (Brute Force) under Credential Access."
        ],
        "contexts": [
            [
                "MITRE ATT&CK T1110 (Brute Force): Adversaries use brute force techniques "
                "such as repeated failed logins or password spraying to gain access to accounts."
            ]
        ],
        "ground_truth": [
            "MITRE ATT&CK T1110 (Brute Force), Credential Access tactic."
        ],
    }

    dataset = Dataset.from_dict(samples)
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision],
    )
    print(result)


if __name__ == "__main__":
    run_rag_eval()
