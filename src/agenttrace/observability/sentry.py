
import os

import sentry_sdk
from dotenv import load_dotenv


def init_sentry() -> bool:
    """Initialize Sentry when a DSN is configured.

    Returns:
        True if Sentry was initialized, otherwise False.
    """
    load_dotenv()

    dsn = os.getenv("SENTRY_DSN", "").strip()

    # Allow local development without a Sentry account or DSN.
    if not dsn:
        return False

    environment = os.getenv("APP_ENV", "development")
    app_name = os.getenv("APP_NAME", "AgentTrace AI")

    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        traces_sample_rate=1.0,
        release="agenttrace-ai@0.1.0",
    )

    sentry_sdk.set_tag("application", app_name)

    return True
