
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class SQLiteStore:
    """Persist AgentTrace AI research runs and evaluation results."""

    def __init__(self, db_path: str | Path = "data/agenttrace.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        """Create the research runs table when it does not exist."""
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS research_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    model TEXT,
                    prompt_tokens INTEGER,
                    completion_tokens INTEGER,
                    total_duration_ns INTEGER,
                    answer_coverage REAL,
                    retrieval_relevance REAL,
                    evaluation_passed INTEGER,
                    sources_json TEXT NOT NULL DEFAULT '[]'
                )
                """
            )

    def save_run(self, result: dict[str, Any]) -> int:
        """Save one research result and return its database ID."""
        if not isinstance(result, dict):
            raise TypeError("Research result must be a dictionary.")

        question = result.get("question")
        answer = result.get("answer")

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Research question cannot be empty.")

        if not isinstance(answer, str):
            raise ValueError("Research answer must be a string.")

        evaluation = result.get("evaluation") or {}

        if not isinstance(evaluation, dict):
            raise ValueError("Evaluation must be a dictionary.")

        sources = result.get("sources", [])

        if not isinstance(sources, list):
            raise ValueError("Sources must be a list.")

        created_at = datetime.now(timezone.utc).isoformat()

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO research_runs (
                    created_at,
                    question,
                    answer,
                    model,
                    prompt_tokens,
                    completion_tokens,
                    total_duration_ns,
                    answer_coverage,
                    retrieval_relevance,
                    evaluation_passed,
                    sources_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    created_at,
                    question.strip(),
                    answer,
                    result.get("model"),
                    result.get("prompt_tokens"),
                    result.get("completion_tokens"),
                    result.get("total_duration_ns"),
                    evaluation.get("answer_coverage"),
                    evaluation.get("retrieval_relevance"),
                    (
                        int(evaluation["passed"])
                        if "passed" in evaluation
                        else None
                    ),
                    json.dumps(sources),
                ),
            )
            return int(cursor.lastrowid)

    def get_run(self, run_id: int) -> dict[str, Any] | None:
        """Retrieve one research run by its ID."""
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM research_runs WHERE id = ?",
                (run_id,),
            ).fetchone()

        if row is None:
            return None

        result = dict(row)
        result["sources"] = json.loads(result.pop("sources_json"))
        result["evaluation"] = None

        if result["answer_coverage"] is not None:
            result["evaluation"] = {
                "answer_coverage": result["answer_coverage"],
                "retrieval_relevance": result["retrieval_relevance"],
                "passed": (
                    bool(result["evaluation_passed"])
                    if result["evaluation_passed"] is not None
                    else None
                ),
            }

        result.pop("evaluation_passed")
        return result

    def list_runs(self, limit: int = 20) -> list[dict[str, Any]]:
        """Return the most recent research runs."""
        if limit < 1:
            raise ValueError("Limit must be greater than zero.")

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, created_at, question, model,
                       prompt_tokens, completion_tokens,
                       total_duration_ns, answer_coverage,
                       retrieval_relevance, evaluation_passed
                FROM research_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            {
                **dict(row),
                "evaluation_passed": (
                    bool(row["evaluation_passed"])
                    if row["evaluation_passed"] is not None
                    else None
                ),
            }
            for row in rows
        ]

    def count_runs(self) -> int:
        """Return the total number of stored research runs."""
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS total FROM research_runs"
            ).fetchone()

        return int(row["total"])
