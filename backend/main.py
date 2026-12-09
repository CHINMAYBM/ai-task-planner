
import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from schemas import GoalRequest, TaskPlan
from services.ai_service import (
    generate_task_plan,
    AIServiceError,
    UnclearGoalError
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


app = FastAPI(
    title="AI Task Planner",
    description="AI-powered task breakdown application",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

frontend_url = os.getenv("FRONTEND_URL")

if frontend_url:
    allowed_origins.append(frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Task Planner"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/api/plan", response_model=TaskPlan)
def create_task_plan(request: GoalRequest):

    try:
        return generate_task_plan(request.goal)

    except UnclearGoalError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    except AIServiceError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    except Exception:
        logger.exception("Unexpected task generation error")

        raise HTTPException(
            status_code=500,
            detail="An unexpected server error occurred"
        )
