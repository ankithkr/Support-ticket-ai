# AI Ticket Assistant

AI-powered customer support ticket analytics system built as part of the DOTMappers AI Engineer Assessment.

## Features

- Natural language querying of support ticket data using an LLM
- Automated anomaly detection for support operations
- REST API built with FastAPI
- Interactive UI built with Gradio
- SQLite-backed analytics layer
- Dockerized deployment

---

## Prerequisites

### Option 1: Docker

- Docker Desktop

### Option 2: Local Python Setup

- Python 3.11+
- Groq API key

---

## Environment Setup

Create a `.env` file in the project root:

```env
GROQ_API_KEY=YOUR_GROQ_API_KEY
GROQ_MODEL=llama-3.3-70b-versatile
```

---

## Run with Docker

Build and start the application:

```bash
docker compose up --build
```

Application URLs:

```text
Swagger Docs: http://localhost:8000/docs
Gradio UI:    http://localhost:8000/ui
Health Check: http://localhost:8000/health
```

To stop the application:

```bash
docker compose down
```

---

## Run Locally

Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
uvicorn app.main:app --reload
```

Application URLs:

```text
Swagger Docs: http://localhost:8000/docs
Gradio UI:    http://localhost:8000/ui
```

---

## Running Tests

Execute all tests:

```bash
pytest
```

Expected result:

```text
11 passed
```

---

## Project Structure

```text
.
├── app/
│   ├── main.py
│   ├── database.py
│   ├── query_engine.py
│   ├── anomaly_engine.py
│   ├── gradio_ui.py
│   └── models.py
│
├── data/
│   └── support_tickets.csv
│
├── prompts/
│   ├── sql_prompt.txt
│   └── answer_prompt.txt
│
├── tests/
│   ├── test_health.py
│   ├── test_query_endpoint.py
│   ├── test_sql_guard.py
│   └── test_anomaly_engine.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## File Descriptions

| File | Purpose |
|---|---|
| `app/main.py` | FastAPI application entrypoint, API routes, and Gradio mount |
| `app/database.py` | SQLite initialization, CSV ingestion, and database helper functions |
| `app/query_engine.py` | LLM-driven Text-to-SQL pipeline, SQL validation, and answer generation |
| `app/anomaly_engine.py` | Rule-based anomaly detection logic |
| `app/gradio_ui.py` | Gradio browser UI with query, anomaly, and dashboard tabs |
| `app/models.py` | Pydantic request and response models |
| `prompts/sql_prompt.txt` | Prompt template used for SQL generation |
| `prompts/answer_prompt.txt` | Prompt template used for answer generation |
| `tests/` | Automated test suite |
| `Dockerfile` | Docker image build configuration |
| `docker-compose.yml` | Single-command application startup configuration |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variable template |

---

## Available API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Application health check |
| `POST` | `/query` | Natural language querying endpoint |
| `GET` | `/anomalies` | Returns anomaly report |
| `GET` | `/stats` | Returns dashboard statistics |

---

## Sample Query Request

```http
POST /query
```

```json
{
  "question": "How many tickets are currently open?"
}
```

Sample response:

```json
{
  "question": "How many tickets are currently open?",
  "sql": "SELECT COUNT(*) AS open_ticket_count FROM tickets WHERE status = 'Open'",
  "rows": [
    {
      "open_ticket_count": 111
    }
  ],
  "answer": "Based on the current ticket dataset, there are 111 open tickets."
}
```

---

## Sample Questions

- How many tickets are currently open?
- Which agent resolved the most tickets?
- Show me all Critical tickets not resolved within 12 hours.
- What is the average customer rating for Technical category tickets?
- Are there any anomalies in the ticket dataset?