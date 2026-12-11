
import pytest
from fastapi.testclient import TestClient

from agenttrace.api import main
from agenttrace.storage.sqlite_store import SQLiteStore


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_store = SQLiteStore(tmp_path / "test_api.db")

    class FakeResearchAgent:
        def research(self, question, expected_facts=None):
            result = {
                "question": question,
                "answer": "An AI research agent uses a language model.",
                "sources": [
                    {"source": "ai_research.txt", "score": 2}
                ],
                "model": "qwen3:4b-instruct",
                "prompt_tokens": 100,
                "completion_tokens": 50,
                "total_duration_ns": 2_000_000_000,
            }

            if expected_facts is not None:
                result["evaluation"] = {
                    "answer_coverage": 1.0,
                    "retrieval_relevance": 1.0,
                    "matched_facts": expected_facts,
                    "missing_facts": [],
                    "passed": True,
                }

            return result

    monkeypatch.setattr(main, "storage", test_store)
    monkeypatch.setattr(main, "research_agent", FakeResearchAgent())

    return TestClient(main.app)


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "AgentTrace AI is running"
    assert response.json()["version"] == "0.3.0"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["database"] == "connected"
    assert response.json()["stored_runs"] == 0


def test_research_saves_run(client):
    response = client.post(
        "/research",
        json={"question": "What is an AI research agent?"},
    )

    assert response.status_code == 200

    result = response.json()
    assert result["run_id"] == 1
    assert result["question"] == "What is an AI research agent?"

    history = client.get("/runs")
    assert history.status_code == 200
    assert history.json()["total"] == 1
    assert len(history.json()["runs"]) == 1


def test_research_saves_evaluation(client):
    response = client.post(
        "/research",
        json={
            "question": "What are the components?",
            "expected_facts": ["Language Model"],
        },
    )

    assert response.status_code == 200
    assert response.json()["evaluation"]["passed"] is True

    run_id = response.json()["run_id"]
    saved = client.get(f"/runs/{run_id}")

    assert saved.status_code == 200
    assert saved.json()["evaluation"]["answer_coverage"] == 1.0
    assert saved.json()["evaluation"]["passed"] is True


def test_list_runs_endpoint(client):
    client.post(
        "/research",
        json={"question": "First question"},
    )
    client.post(
        "/research",
        json={"question": "Second question"},
    )

    response = client.get("/runs")

    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert len(response.json()["runs"]) == 2
    assert response.json()["runs"][0]["question"] == "Second question"


def test_get_unknown_run_returns_404(client):
    response = client.get("/runs/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Research run not found."


def test_research_rejects_empty_question(client):
    response = client.post(
        "/research",
        json={"question": ""},
    )

    assert response.status_code == 422
