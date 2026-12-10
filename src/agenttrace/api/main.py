from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agenttrace.agent import ResearchAgent
from agenttrace.observability.sentry import init_sentry


init_sentry()

app = FastAPI(
    title="AgentTrace AI",
    description="An observable, evaluated AI research agent.",
    version="0.2.0",
)

research_agent = ResearchAgent()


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
        "version": "0.2.0",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/research")
async def research(request: ResearchRequest):
    try:
        result = research_agent.research(
            question=request.question,
            expected_facts=request.expected_facts,
        )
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