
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

            prompt = f"""You are AgentTrace AI, a precise and complete research assistant.

Your task is to answer the user's question using the supplied knowledge base.

RESEARCH COMPLETENESS REQUIREMENTS:

1. Read every supplied knowledge-base passage before answering.
2. Identify all numbered sections and their headings that are relevant
   to the user's question.
3. If the user asks for the main components, include EVERY documented
   component, not just the first few.
4. Preserve the exact component names used in the knowledge base.
5. Explain each component briefly using its documented description.
6. Do not invent additional components or replace documented headings
   with unrelated concepts.
7. Before finishing, check that every relevant numbered section
   has been covered.
8. If the knowledge base does not provide enough information,
   clearly explain that limitation.

KNOWLEDGE BASE:
{context}

RESEARCH QUESTION:
{question}

Write a numbered answer with one section for every relevant
documented component. Be complete, accurate, and concise.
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
