
from dataclasses import dataclass


@dataclass
class EvaluationResult:
    question: str
    answer: str
    expected_facts: list[str]
    matched_facts: list[str]
    missing_facts: list[str]
    answer_coverage: float
    retrieval_relevance: float
    passed: bool


class ResearchEvaluator:
    """Evaluate answer completeness and retrieval fact coverage."""

    def evaluate(
        self,
        question: str,
        answer: str,
        expected_facts: list[str],
        retrieved_documents: list[dict],
        minimum_coverage: float = 0.7,
    ) -> EvaluationResult:

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if not expected_facts:
            raise ValueError("Expected facts cannot be empty.")

        if not 0 <= minimum_coverage <= 1:
            raise ValueError("Minimum coverage must be between 0 and 1.")

        normalized_answer = answer.lower()

        matched_facts = [
            fact
            for fact in expected_facts
            if fact.lower() in normalized_answer
        ]

        missing_facts = [
            fact
            for fact in expected_facts
            if fact.lower() not in normalized_answer
        ]

        answer_coverage = len(matched_facts) / len(expected_facts)

        retrieved_content = " ".join(
            str(document.get("content", ""))
            for document in retrieved_documents
        ).lower()

        retrieved_facts = [
            fact
            for fact in expected_facts
            if fact.lower() in retrieved_content
        ]

        retrieval_relevance = (
            len(retrieved_facts) / len(expected_facts)
        )

        return EvaluationResult(
            question=question,
            answer=answer,
            expected_facts=expected_facts,
            matched_facts=matched_facts,
            missing_facts=missing_facts,
            answer_coverage=round(answer_coverage, 4),
            retrieval_relevance=round(retrieval_relevance, 4),
            passed=answer_coverage >= minimum_coverage,
        )
