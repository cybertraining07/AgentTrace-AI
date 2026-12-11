
import httpx
import sentry_sdk

from agenttrace.config import settings


class OllamaClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        self.model = settings.OLLAMA_MODEL

    def generate(self, prompt: str) -> dict:
        """Generate a response and record model metrics in Sentry."""

        with sentry_sdk.start_span(
            name="ollama.generate",
            attributes={
                "llm.model": self.model,
                "llm.provider": "ollama",
            },
        ) as span:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": settings.AGENT_TEMPERATURE,
                        },
                    },
                )
                response.raise_for_status()
                result = response.json()

            prompt_tokens = int(result.get("prompt_eval_count") or 0)
            completion_tokens = int(result.get("eval_count") or 0)
            duration = int(result.get("total_duration") or 0)

            span.set_attribute(
                "gen_ai.usage.input_tokens", prompt_tokens
            )
            span.set_attribute(
                "gen_ai.usage.output_tokens", completion_tokens
            )
            span.set_attribute("llm.total_duration_ns", duration)

            return {
                "response": result.get("response", ""),
                "model": result.get("model", self.model),
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_duration_ns": duration,
            }
