from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from agenttrace.observability.sentry import init_sentry

init_sentry()

app = FastAPI(title="AgentTrace AI")


@app.get("/")
async def home():
    return {"message": "AgentTrace AI is running"}


@app.get("/sentry-debug")
async def trigger_error():
    division_by_zero = 1 / 0
    return {"result": division_by_zero}