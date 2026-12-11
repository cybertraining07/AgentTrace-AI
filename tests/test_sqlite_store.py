
import pytest

from agenttrace.storage.sqlite_store import SQLiteStore


@pytest.fixture
def store(tmp_path):
    db_path = tmp_path / "test_agenttrace.db"
    return SQLiteStore(db_path)


@pytest.fixture
def research_result():
    return {
        "question": "What are the components of an AI research agent?",
        "answer": "The main components are a language model and knowledge retrieval.",
        "sources": [
            {"source": "ai_research.txt", "score": 2}
        ],
        "model": "qwen3:4b-instruct",
        "prompt_tokens": 120,
        "completion_tokens": 80,
        "total_duration_ns": 5_000_000_000,
        "evaluation": {
            "answer_coverage": 1.0,
            "retrieval_relevance": 1.0,
            "passed": True,
        },
    }


def test_store_initializes_database(store):
    assert store.db_path.exists()
    assert store.count_runs() == 0


def test_save_and_retrieve_research_run(store, research_result):
    run_id = store.save_run(research_result)

    saved = store.get_run(run_id)

    assert saved is not None
    assert saved["question"] == research_result["question"]
    assert saved["answer"] == research_result["answer"]
    assert saved["model"] == "qwen3:4b-instruct"
    assert saved["prompt_tokens"] == 120
    assert saved["completion_tokens"] == 80
    assert saved["evaluation"]["answer_coverage"] == 1.0
    assert saved["evaluation"]["passed"] is True
    assert saved["sources"] == research_result["sources"]


def test_save_run_without_evaluation(store):
    result = {
        "question": "What is observability?",
        "answer": "Observability helps monitor system behavior.",
        "sources": [],
        "model": "qwen3:4b-instruct",
    }

    run_id = store.save_run(result)
    saved = store.get_run(run_id)

    assert saved is not None
    assert saved["evaluation"] is None


def test_get_run_returns_none_for_unknown_id(store):
    assert store.get_run(999) is None


def test_list_runs_returns_newest_first(store, research_result):
    first_id = store.save_run(research_result)

    second_result = {
        **research_result,
        "question": "What is knowledge retrieval?",
    }
    second_id = store.save_run(second_result)

    runs = store.list_runs()

    assert len(runs) == 2
    assert runs[0]["id"] == second_id
    assert runs[1]["id"] == first_id


def test_list_runs_respects_limit(store, research_result):
    for number in range(3):
        result = {
            **research_result,
            "question": f"Research question {number}",
        }
        store.save_run(result)

    runs = store.list_runs(limit=2)

    assert len(runs) == 2


def test_list_runs_rejects_invalid_limit(store):
    with pytest.raises(ValueError):
        store.list_runs(limit=0)


def test_save_run_rejects_empty_question(store):
    with pytest.raises(ValueError):
        store.save_run({
            "question": " ",
            "answer": "Some answer",
        })


def test_save_run_rejects_non_string_answer(store):
    with pytest.raises(ValueError):
        store.save_run({
            "question": "A valid question",
            "answer": None,
        })


def test_save_run_rejects_invalid_result_type(store):
    with pytest.raises(TypeError):
        store.save_run("not a dictionary")
