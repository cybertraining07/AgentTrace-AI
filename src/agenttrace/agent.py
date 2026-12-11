
import sentry_sdk

from agenttrace.evaluation.evaluator import ResearchEvaluator
from agenttrace.llm.ollama_client import OllamaClient
from agenttrace.tools.knowledge_search import KnowledgeSearch


class ResearchAgent:
    def __init__(self):
        self.llm = OllamaClient()
        self.knowledge = KnowledgeSearch()
        self.evaluator = ResearchEvaluator()

    def research(
        self,
        question: str,
        expected_facts: list[str] | None = None,
    ) -> dict:
        """Retrieve knowledge, generate an answer, and optionally evaluate it."""

        question = question.strip()

        if not question:
            raise ValueError("Research question cannot be empty.")

        with sentry_sdk.start_span(name="agent.research"):
            sentry_sdk.set_attributes({
                "agent.name": "AgentTrace AI",
                "agent.operation": "research",
            })

            documents = self.knowledge.search(question, top_k=10)

            context = "\n\n".join(
                f"Source: {item['source']}\n{item['content']}"
                for item in documents
            )

            if not context:
                context = "No relevant documents were found."

            prompt = f"""You are AgentTrace AI, a reliable research assistant.

Answer the research question using only the supplied knowledge base.

REQUIREMENTS:
- Read all supplied passages.
- Include every relevant documented component.
- Preserve exact component names and explain each briefly.
- Do not invent facts or omit relevant numbered sections.
- If information is insufficient, state the limitation.
- Verify that all relevant components are covered before responding.

KNOWLEDGE BASE:
{context}

RESEARCH QUESTION:
{question}

Provide a clear, concise, numbered answer.
"""

            result = self.llm.generate(prompt)
            answer = result["response"]

            response = {
                "question": question,
                "answer": answer,
                "sources": [
                    {
                        "source": item["source"],
                        "score": item["score"],
                    }
                    for item in documents
                ],
                "model": result["model"],
                "prompt_tokens": result["prompt_tokens"],
                "completion_tokens": result["completion_tokens"],
                "total_duration_ns": result["total_duration_ns"],
            }

            if expected_facts is not None:
                with sentry_sdk.start_span(
                    name="agent.evaluate"
                ) as evaluation_span:

                    evaluation = self.evaluator.evaluate(
                        question=question,
                        answer=answer,
                        expected_facts=expected_facts,
                        retrieved_documents=documents,
                    )

                    evaluation_span.set_attributes({
                        "evaluation.answer_coverage": evaluation.answer_coverage,
                        "evaluation.retrieval_relevance": evaluation.retrieval_relevance,
                        "evaluation.passed": evaluation.passed,
                    })

                    response["evaluation"] = {
                        "answer_coverage": evaluation.answer_coverage,
                        "retrieval_relevance": evaluation.retrieval_relevance,
                        "matched_facts": evaluation.matched_facts,
                        "missing_facts": evaluation.missing_facts,
                        "passed": evaluation.passed,
                    }

            return response
