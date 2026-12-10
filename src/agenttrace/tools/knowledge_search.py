from pathlib import Path

import sentry_sdk


PROJECT_ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE_DIR = PROJECT_ROOT / "data" / "knowledge"


class KnowledgeSearch:
    def __init__(self, knowledge_dir: Path = KNOWLEDGE_DIR):
        self.knowledge_dir = Path(knowledge_dir)

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """Search local text documents using simple keyword matching."""

        with sentry_sdk.start_span(name="knowledge.search"):
            if not query.strip():
                return []

            if top_k < 1:
                raise ValueError("top_k must be at least 1")

            terms = set(query.lower().split())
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
                    paragraph_terms = set(paragraph.lower().split())
                    score = len(terms.intersection(paragraph_terms))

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