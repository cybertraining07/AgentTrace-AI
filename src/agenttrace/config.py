import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_NAME = os.getenv("APP_NAME", "AgentTrace AI")
    APP_ENV = os.getenv("APP_ENV", "development")

    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    )

    OLLAMA_MODEL = os.getenv(
        "OLLAMA_MODEL",
        "qwen3:4b-instruct",
    )

    AGENT_TEMPERATURE = float(
        os.getenv("AGENT_TEMPERATURE", "0.2")
    )

    AGENT_MAX_STEPS = int(
        os.getenv("AGENT_MAX_STEPS", "5")
    )


settings = Settings()