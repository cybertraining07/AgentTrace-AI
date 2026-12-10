import re
from pathlib import Path

import sentry_sdk


PROJECT_ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE_DIR = PROJECT_ROOT / "data" / "knowledge"

STOP_WORDS = {
    "what", "are", "the", "of", "a", "an", "is",
    "and", "or", "in", "on", "to", "for", "with",
    "does", "do", "how", "why", "which", "who",
    "main", "about",
}


class KnowledgeSearch:
    def __init__(self, knowledge_dir: Path = KNOWLEDGE_DIR):
        self.knowledge_dir = Path(knowledge_dir)

    def _tokenize(self, text: str) -> set[str]:
        """Normalize text into searchable words."""
        words = re.findall(r"\b[a-z0-9]+\b", text.lower())
        return {
            word for word in words
            if word not in STOP_WORDS
        }

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """Search documents using keyword matching and section awareness."""

        with sentry_sdk.start_span(name="knowledge.search"):
            if not query.strip():
                return []

            if top_k < 1:
                raise ValueError("top_k must be at least 1")

            query_terms = self._tokenize(query)
            component_query = bool(re.search(r"\bcomponents?\b", query.lower()))

            results = []

            if not self.knowledge_dir.exists():
                return []

            for file_path in self.knowledge_dir.glob("*.txt"):
                content = file_path.read_text(encoding="utf-8")

                paragraphs = [
                    paragraph.strip()
                    for paragraph in content.split("\n\n")
                    if paragraph.strip()
                ]

                for paragraph in paragraphs:
                    paragraph_terms = self._tokenize(paragraph)

                    score = len(
                        query_terms.intersection(paragraph_terms)
                    )

                    is_numbered_section = bool(
                        re.match(r"^\d+\.\s+", paragraph)
                    )

                    # Include all numbered sections when the user
                    # asks about the documented components.
                    if component_query and is_numbered_section:
                        score = max(score, 1)

                    if score > 0:
                        results.append({
                            "source": file_path.name,
                            "content": paragraph,
                            "score": score,
                        })

            results.sort(
                key=lambda item: item["score"],
                reverse=True,
            )

            return results[:top_k]