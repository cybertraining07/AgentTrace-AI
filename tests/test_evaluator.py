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
            {"source": "ai_research.txt", "score": 3},
            {"source": "ai_research.txt", "score": 2},
        ],
    )

    assert result.answer_coverage == 1.0
    assert result.retrieval_relevance == 1.0
    assert result.passed is True
    assert result.missing_facts == []


def test_evaluator_detects_missing_facts(evaluator):
    result = evaluator.evaluate(
        question="What does observability track?",
        answer="Observability tracks model calls.",
        expected_facts=[
            "model calls",
            "latency",
            "token usage",
        ],
        retrieved_documents=[
            {"source": "ai_research.txt", "score": 2},
        ],
    )

    assert result.answer_coverage == 0.3333
    assert result.missing_facts == ["latency", "token usage"]
    assert result.passed is False


def test_evaluator_handles_no_retrieved_documents(evaluator):
    result = evaluator.evaluate(
        question="What is AI?",
        answer="AI is artificial intelligence.",
        expected_facts=["artificial intelligence"],
        retrieved_documents=[],
    )

    assert result.retrieval_relevance == 0.0


def test_evaluator_rejects_empty_question(evaluator):
    with pytest.raises(ValueError):
        evaluator.evaluate(
            question=" ",
            answer="Some answer",
            expected_facts=["fact"],
            retrieved_documents=[],
        )


def test_evaluator_rejects_empty_expected_facts(evaluator):
    with pytest.raises(ValueError):
        evaluator.evaluate(
            question="What is AI?",
            answer="Some answer",
            expected_facts=[],
            retrieved_documents=[],
        )


def test_evaluator_rejects_invalid_coverage_threshold(evaluator):
    with pytest.raises(ValueError):
        evaluator.evaluate(
            question="What is AI?",
            answer="Some answer",
            expected_facts=["fact"],
            retrieved_documents=[],
            minimum_coverage=1.5,
        )