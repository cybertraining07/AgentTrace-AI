import pytest

from agenttrace.agent import ResearchAgent


class FakeKnowledgeSearch:
    def search(self, query, top_k=3):
        return [
            {
                "source": "ai_research.txt",
                "content": "Observability tracks model calls, latency, and token usage.",
                "score": 2,
            }
        ]


class FakeLLM:
    def generate(self, prompt):
        if "No relevant documents were found." in prompt:
            answer = "The knowledge base does not contain enough information."
        else:
            assert "Observability tracks model calls" in prompt
            answer = "Observability tracks model calls, latency, and token usage."

        return {
            "response": answer,
            "model": "qwen3:4b-instruct",
            "prompt_tokens": 100,
            "completion_tokens": 15,
            "total_duration_ns": 2_000_000_000,
        }


def create_agent():
    agent = ResearchAgent()
    agent.knowledge = FakeKnowledgeSearch()
    agent.llm = FakeLLM()
    return agent


def test_research_agent_returns_grounded_answer():
    agent = create_agent()

    result = agent.research("What does observability track?")

    assert result["answer"].startswith("Observability")
    assert result["model"] == "qwen3:4b-instruct"
    assert result["sources"][0]["source"] == "ai_research.txt"
    assert result["prompt_tokens"] == 100


def test_research_agent_rejects_empty_question():
    agent = ResearchAgent()

    with pytest.raises(ValueError):
        agent.research("   ")


def test_research_agent_handles_no_matching_documents():
    agent = create_agent()
    agent.knowledge.search = lambda query, top_k=3: []

    result = agent.research("What is observability?")

    assert result["sources"] == []
    assert "does not contain enough information" in result["answer"]


def test_research_agent_evaluates_answer():
    agent = create_agent()

    result = agent.research(
        "What does observability track?",
        expected_facts=[
            "model calls",
            "latency",
            "token usage",
        ],
    )

    evaluation = result["evaluation"]

    assert evaluation["answer_coverage"] == 1.0
    assert evaluation["retrieval_relevance"] == 1.0
    assert evaluation["passed"] is True
    assert evaluation["missing_facts"] == []


def test_research_agent_detects_incomplete_answer():
    agent = create_agent()

    agent.llm.generate = lambda prompt: {
        "response": "Observability tracks model calls.",
        "model": "qwen3:4b-instruct",
        "prompt_tokens": 50,
        "completion_tokens": 8,
        "total_duration_ns": 1_000_000_000,
    }

    result = agent.research(
        "What does observability track?",
        expected_facts=[
            "model calls",
            "latency",
            "token usage",
        ],
    )

    evaluation = result["evaluation"]

    assert evaluation["answer_coverage"] == 0.3333
    assert evaluation["passed"] is False
    assert evaluation["missing_facts"] == ["latency", "token usage"]


def test_research_agent_skips_evaluation_when_expected_facts_omitted():
    agent = create_agent()

    result = agent.research("What does observability track?")

    assert "evaluation" not in result