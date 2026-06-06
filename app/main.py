import os
from contextlib import asynccontextmanager

import gradio as gr
from fastapi import FastAPI, HTTPException

from app.anomaly_engine import detect_anomalies
from app.database import get_basic_stats, get_connection, load_csv_to_sqlite
from app.gradio_ui import create_gradio_app
from app.models import (
    AnomalyResponse,
    HealthResponse,
    QueryRequest,
    QueryResponse,
    StatsResponse,
)
from app.query_engine import process_question


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_csv_to_sqlite()
    yield


app = FastAPI(
    title="AI Ticket Assistant",
    description="AI-powered customer support ticket analytics system",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
def health():
    database_status = "disconnected"

    try:
        conn = get_connection()
        conn.execute("SELECT 1")
        conn.close()
        database_status = "connected"
    except Exception:
        database_status = "disconnected"

    llm_status = "configured" if os.getenv("GROQ_API_KEY") else "missing_api_key"

    overall_status = (
        "healthy"
        if database_status == "connected" and llm_status == "configured"
        else "degraded"
    )

    return {
        "status": overall_status,
        "database": database_status,
        "llm": llm_status,
    }


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest):
    try:
        return process_question(request.question)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected query processing error: {str(exc)}",
        )


@app.get("/anomalies", response_model=AnomalyResponse)
def anomalies():
    try:
        return detect_anomalies()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected anomaly detection error: {str(exc)}",
        )


@app.get("/stats", response_model=StatsResponse)
def stats():
    try:
        return get_basic_stats()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected stats error: {str(exc)}",
        )


gradio_app = create_gradio_app()
app = gr.mount_gradio_app(app, gradio_app, path="/ui")