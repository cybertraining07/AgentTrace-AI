from pathlib import Path

import pytest

from agenttrace.tools.knowledge_search import KnowledgeSearch


@pytest.fixture
def knowledge_dir(tmp_path: Path) -> Path:
    (tmp_path / "ai.txt").write_text(
        "AI research agents use language models.\n\n"
        "Observability tracks latency and token usage.",
        encoding="utf-8",
    )
    (tmp_path / "data.txt").write_text(
        "Data retrieval searches relevant documents.",
        encoding="utf-8",
    )
    return tmp_path


def test_search_returns_relevant_results(knowledge_dir):
    search = KnowledgeSearch(knowledge_dir)

    results = search.search("observability latency")

    assert len(results) == 1
    assert results[0]["source"] == "ai.txt"
    assert results[0]["score"] == 2


def test_search_returns_empty_for_blank_query(knowledge_dir):
    search = KnowledgeSearch(knowledge_dir)

    assert search.search("   ") == []


def test_search_respects_top_k(knowledge_dir):
    search = KnowledgeSearch(knowledge_dir)

    results = search.search("AI research language data retrieval", top_k=1)

    assert len(results) == 1


def test_search_rejects_invalid_top_k(knowledge_dir):
    search = KnowledgeSearch(knowledge_dir)

    with pytest.raises(ValueError):
        search.search("AI research", top_k=0)


def test_search_handles_missing_directory(tmp_path):
    search = KnowledgeSearch(tmp_path / "missing")

    assert search.search("anything") == []
def test_component_query_returns_all_numbered_sections(tmp_path):
    knowledge_file = tmp_path / "ai_research.txt"

    knowledge_file.write_text(
        "AI research agents have several components:\n\n"
        "1. Language Model\nThe model generates responses.\n\n"
        "2. Knowledge Retrieval\nRetrieves relevant information.\n\n"
        "3. Tools\nTools perform tasks.\n\n"
        "4. Observability\nTracks execution and latency.\n\n"
        "5. Evaluation\nMeasures answer quality.\n\n"
        "6. Optimization\nImproves performance.",
        encoding="utf-8",
    )

    search = KnowledgeSearch(tmp_path)

    results = search.search(
        "What are the main components of an AI research agent?",
        top_k=10,
    )

    retrieved_content = "\n".join(
        item["content"] for item in results
    )

    expected_sections = [
        "Language Model",
        "Knowledge Retrieval",
        "Tools",
        "Observability",
        "Evaluation",
        "Optimization",
    ]

    for section in expected_sections:
        assert section in retrieved_content