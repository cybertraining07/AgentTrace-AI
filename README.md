# AgentTrace AI

**An observable, evaluated, and performance-optimized local AI research agent.**

AgentTrace AI is a Python-based research agent that retrieves information from a local knowledge base, generates grounded answers using Ollama, evaluates answer coverage, persists research runs in SQLite, and provides observability through Sentry tracing.

Built for the **DEV Community Sentry Agent Tracing Challenge**.

[GitHub Repository](https://github.com/cybertraining07/AgentTrace-AI)

---

## Features

- **AI Research Agent:** Generates research answers using a locally hosted Qwen3 model.
- **Knowledge Retrieval:** Searches a local knowledge base using keyword-based matching.
- **LLM Observability:** Instruments model generation and agent operations with Sentry spans.
- **Automatic Evaluation:** Measures expected-fact coverage in generated answers and retrieved documents.
- **Performance Monitoring:** Records latency, prompt tokens, and completion tokens.
- **SQLite Persistence:** Stores research questions, answers, evaluation results, and run metadata.
- **REST API:** Exposes research and historical run endpoints through FastAPI.
- **Interactive Dashboard:** Uses Streamlit to submit research questions and inspect results.
- **Automated Testing:** Includes pytest coverage for the agent, API, evaluator, retrieval, and storage components.

## Architecture

```text
                 User
                  |
                  v
          Streamlit Dashboard
                  |
                  v
              FastAPI
                  |
                  v
            Research Agent
                  |
          +-------+-------+
          |               |
          v               v
    Knowledge Search   Ollama Client
          |               |
          v               v
    Local Knowledge    Qwen3 Model
       Base                |
          |               |
          +-------+-------+
                  |
                  v
          Research Answer
                  |
                  v
          Research Evaluator
                  |
                  v
          SQLite Persistence

       Sentry Observability
       Traces agent and model
       operations and evaluation
       metadata.
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application development |
| Ollama | Local model execution |
| Qwen3 | Research answer generation |
| FastAPI | REST API |
| Streamlit | Interactive dashboard |
| Sentry Python SDK | Tracing and observability |
| SQLite | Research run persistence |
| Pytest | Automated testing |
| Git and GitHub | Version control |

## Performance Benchmark

A preliminary comparison was conducted using the same research question, expected facts, and Qwen3 model on a CPU-only environment.

| Metric | Baseline | Optimized |
|---|---:|---:|
| Average latency | 24.98 s | 11.69 s |
| Prompt tokens | 490 | 388 |
| Completion tokens | 270 | 122 |
| Answer coverage | 100% | 100% |
| Expected-fact retrieval coverage | 100% | 100% |

### Measured changes

- Average latency decreased by approximately **53.2%**.
- Prompt tokens decreased by approximately **20.8%**.
- Completion tokens decreased by approximately **54.8%**.
- Answer coverage remained at 100% across the tested runs.

**Benchmark limitations:** Each configuration was tested three times. Results are preliminary and can be affected by CPU warm-up and runtime variability. They should not be interpreted as statistically conclusive.

See [`reports/performance_benchmark.md`](reports/performance_benchmark.md) for the methodology and detailed results.

## Evaluation

The evaluator checks whether expected facts appear in the generated answer and retrieved document content.

It reports:

- `answer_coverage`: Proportion of expected facts found in the generated answer.
- `retrieval_relevance`: Existing API field representing exact expected-fact retrieval coverage. It is not a semantic relevance score.
- `matched_facts`: Expected facts found in the answer.
- `missing_facts`: Expected facts not found in the answer.
- `passed`: Whether answer coverage meets the configured minimum threshold.

## Installation

### Requirements

- Python 3.13
- Git
- Ollama
- A locally available Qwen3 model

Clone the repository:

```powershell
git clone https://github.com/cybertraining07/AgentTrace-AI.git
cd AgentTrace-AI
```

Create and activate a virtual environment:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements-lock.txt
```

Download the model:

```powershell
ollama pull qwen3:4b-instruct
```

Make sure Ollama is running before submitting research requests.

## Configuration

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Configure the local environment variables in `.env`, including your Sentry DSN where applicable.

**Security:** Never commit `.env`, expose your Sentry DSN, or publish credentials. The repository's `.gitignore` excludes local environment and database files.

## Running the Application

The API and dashboard run in separate PowerShell terminals.

### 1. Start the FastAPI server

```powershell
$env:PYTHONPATH = "$PWD\src"
uvicorn agenttrace.api.main:app --reload
```

API:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 2. Start the Streamlit dashboard

Open a second PowerShell terminal:

```powershell
cd path\to\AgentTrace-AI
.\.venv\Scripts\Activate.ps1
streamlit run dashboard.py
```

Dashboard:

`http://localhost:8501`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Application and database health |
| POST | `/research` | Submit a research question |
| GET | `/runs` | List stored research runs |
| GET | `/runs/{run_id}` | Retrieve a specific research run |

### Example research request

```json
{
  "question": "What are the six main components of an AI research agent?",
  "expected_facts": [
    "Language Model",
    "Knowledge Retrieval",
    "Tools",
    "Observability",
    "Evaluation",
    "Optimization"
  ]
}
```

The response includes the generated answer, source information, model usage metadata, and evaluation results.

## Sentry Observability

AgentTrace AI instruments important operations with Sentry spans, including:

- `agent.research`
- `knowledge.search`
- `ollama.generate`
- `agent.evaluate`

The application records relevant operational metadata, including evaluation metrics and model execution information.

Sentry tracing helps inspect execution paths, identify slow operations, and understand agent behavior.

## Testing

Run the complete test suite:

```powershell
$env:PYTHONPATH = "$PWD\src"
pytest -v
```

The project currently has **36 passing tests** covering the core application components.

## Project Structure

```text
AgentTrace-AI/
│
├── dashboard.py
├── data/
├── reports/
│   └── performance_benchmark.md
├── scripts/
├── src/
│   └── agenttrace/
│       ├── api/
│       ├── evaluation/
│       ├── llm/
│       ├── observability/
│       ├── storage/
│       ├── tools/
│       ├── agent.py
│       └── config.py
│
├── tests/
├── .env.example
├── .gitignore
├── requirements-lock.txt
└── README.md
```

## Project Status

Development started on December 9, 2026.

Current implementation includes:

- Local AI research generation
- Keyword-based knowledge retrieval
- Sentry tracing
- Expected-fact evaluation
- SQLite persistence
- FastAPI endpoints
- Streamlit dashboard
- Preliminary performance benchmarking
- Automated tests

Further improvements and challenge submission materials are in progress.

## License

MIT License.
