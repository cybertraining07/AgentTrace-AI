
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from agenttrace.agent import ResearchAgent
from agenttrace.observability.sentry import init_sentry
from agenttrace.storage.sqlite_store import SQLiteStore


init_sentry()

app = FastAPI(
    title="AgentTrace AI",
    description="An observable, evaluated AI research agent.",
    version="0.3.0",
)

research_agent = ResearchAgent()
storage = SQLiteStore()


class ResearchRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="The research question to investigate.",
    )

    expected_facts: list[str] | None = Field(
        default=None,
        description="Optional facts used to evaluate answer completeness.",
    )


@app.get("/")
async def home():
    return {
        "message": "AgentTrace AI is running",
        "version": "0.3.0",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "database": "connected",
        "stored_runs": storage.count_runs(),
    }


@app.post("/research")
async def research(request: ResearchRequest):
    try:
        result = research_agent.research(
            question=request.question,
            expected_facts=request.expected_facts,
        )

        run_id = storage.save_run(result)
        result["run_id"] = run_id

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="The research request could not be completed.",
        ) from error


@app.get("/runs")
async def list_runs(
    limit: int = Query(default=20, ge=1, le=100),
):
    return {
        "total": storage.count_runs(),
        "runs": storage.list_runs(limit=limit),
    }


@app.get("/runs/{run_id}")
async def get_run(run_id: int):
    result = storage.get_run(run_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Research run not found.",
        )

    return result
