
import pytest

from agenttrace.evaluation.evaluator import ResearchEvaluator


@pytest.fixture
def evaluator():
    return ResearchEvaluator()


def test_evaluator_passes_complete_answer(evaluator):
    result = evaluator.evaluate(
        question="What does observability track?",
        answer="Observability tracks model calls, latency, and token usage.",
        expected_facts=[
            "model calls",
            "latency",
            "token usage",
        ],
        retrieved_documents=[
            {
                "source": "ai_research.txt",
                "score": 3,
                "content": (
                    "Observability tracks model calls, "
                    "latency, and token usage."
                ),
            },
            {
                "source": "ai_research.txt",
                "score": 2,
                "content": "Observability also tracks failures.",
            },
        ],
    )

    assert result.answer_coverage == 1.0
    assert result.retrieval_relevance == 1.0
    assert result.missing_facts == []
    assert result.passed is True


def test_evaluator_detects_missing_facts(evaluator):
    result = evaluator.evaluate(
        question="What does observability track?",
        answer="Observability tracks model calls and latency.",
        expected_facts=[
            "model calls",
            "latency",
            "token usage",
        ],
        retrieved_documents=[
            {
                "source": "ai_research.txt",
                "score": 2,
                "content": "Observability tracks model calls and latency.",
            },
        ],
    )

    assert result.answer_coverage == pytest.approx(0.6667)
    assert result.missing_facts == ["token usage"]
    assert result.passed is False


def test_evaluator_measures_incomplete_retrieval(evaluator):
    result = evaluator.evaluate(
        question="What does observability track?",
        answer="Observability tracks model calls, latency, and token usage.",
        expected_facts=[
            "model calls",
            "latency",
            "token usage",
        ],
        retrieved_documents=[
            {
                "source": "ai_research.txt",
                "score": 2,
                "content": "Observability tracks model calls and latency.",
            },
        ],
    )

    assert result.answer_coverage == 1.0
    assert result.retrieval_relevance == pytest.approx(0.6667)
    assert result.passed is True


def test_evaluator_handles_no_retrieved_documents(evaluator):
    result = evaluator.evaluate(
        question="What does observability track?",
        answer="Observability tracks model calls.",
        expected_facts=["model calls"],
        retrieved_documents=[],
    )

    assert result.answer_coverage == 1.0
    assert result.retrieval_relevance == 0.0
    assert result.passed is True


def test_evaluator_rejects_empty_question(evaluator):
    with pytest.raises(ValueError, match="Question cannot be empty"):
        evaluator.evaluate(
            question="",
            answer="Some answer",
            expected_facts=["fact"],
            retrieved_documents=[],
        )


def test_evaluator_rejects_empty_expected_facts(evaluator):
    with pytest.raises(ValueError, match="Expected facts cannot be empty"):
        evaluator.evaluate(
            question="Some question",
            answer="Some answer",
            expected_facts=[],
            retrieved_documents=[],
        )


def test_evaluator_rejects_invalid_coverage_threshold(evaluator):
    with pytest.raises(
        ValueError,
        match="Minimum coverage must be between 0 and 1",
    ):
        evaluator.evaluate(
            question="Some question",
            answer="Some answer",
            expected_facts=["fact"],
            retrieved_documents=[],
            minimum_coverage=1.5,
        )
