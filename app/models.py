from typing import Any

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3)


class QueryResponse(BaseModel):
    question: str
    sql: str
    rows: list[dict[str, Any]]
    answer: str


class ErrorResponse(BaseModel):
    detail: str


class HealthResponse(BaseModel):
    status: str
    database: str
    llm: str


class StatsResponse(BaseModel):
    total_tickets: int
    tickets_by_status: list[dict[str, Any]]
    tickets_by_priority: list[dict[str, Any]]
    avg_rating_by_agent: list[dict[str, Any]]


class AnomalyResponse(BaseModel):
    summary: dict[str, Any]
    high_priority_unresolved_24h: list[dict[str, Any]]
    long_resolution_time: list[dict[str, Any]]
    slow_first_response: list[dict[str, Any]]