\# AgentTrace AI



An observable, evaluated and optimized AI research agent.



\## Project Goals



\- Build a local AI research agent using Python and Ollama.

\- Integrate Sentry Agent Tracing.

\- Monitor model calls and tool executions.

\- Measure latency, token usage and failures.

\- Investigate and optimize agent performance.

\- Provide a monitoring dashboard and automated tests.



\## Technology Stack



\- Python 3.13

\- Ollama / Qwen3

\- Sentry Python SDK

\- FastAPI

\- Streamlit

\- SQLite

\- Pytest



\## Project Status



Development started December 9, 2026.



This project is being developed for the Sentry Agent Tracing Challenge.



\## Installation



```powershell

py -3.13 -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

pip install -r requirements-lock.txt

```



\## Configuration



Copy `.env.example` to `.env` and configure your local settings.



Never commit `.env` or expose your Sentry DSN.



\## License



MIT

