import httpx
import sentry_sdk

from agenttrace.config import settings


class OllamaClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        self.model = settings.OLLAMA_MODEL

    def generate(self, prompt: str) -> dict:
        """Generate a response and record model metrics in Sentry."""

        with sentry_sdk.start_span(name="ollama.generate"):
            sentry_sdk.set_attributes({
                "llm.model": self.model,
                "llm.provider": "ollama",
            })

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

            prompt_tokens = result.get("prompt_eval_count", 0)
            completion_tokens = result.get("eval_count", 0)
            duration = result.get("total_duration", 0)

            sentry_sdk.set_attributes({
                "llm.prompt_tokens": prompt_tokens,
                "llm.completion_tokens": completion_tokens,
                "llm.total_duration_ns": duration,
            })

            return {
                "response": result.get("response", ""),
                "model": result.get("model", self.model),
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_duration_ns": duration,
            }