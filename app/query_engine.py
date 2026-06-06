import json
import os
import re
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from groq import Groq

from app.database import execute_select_query, get_table_schema

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
SQL_PROMPT_PATH = BASE_DIR / "prompts" / "sql_prompt.txt"
ANSWER_PROMPT_PATH = BASE_DIR / "prompts" / "answer_prompt.txt"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

FORBIDDEN_SQL_KEYWORDS = [
    "insert",
    "update",
    "delete",
    "drop",
    "alter",
    "create",
    "truncate",
    "replace",
    "attach",
    "detach",
    "pragma",
]


def load_prompt(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")

    return path.read_text(encoding="utf-8")


def get_groq_client() -> Groq:
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    return Groq(api_key=GROQ_API_KEY)


def validate_sql(sql: str) -> str:
    cleaned_sql = sql.strip().strip(";")
    lowered = cleaned_sql.lower()

    if not lowered.startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    for keyword in FORBIDDEN_SQL_KEYWORDS:
        pattern = rf"\b{keyword}\b"
        if re.search(pattern, lowered):
            raise ValueError(f"Forbidden SQL keyword detected: {keyword}")

    if ";" in cleaned_sql:
        raise ValueError("Multiple SQL statements are not allowed.")

    if " from tickets" not in lowered:
        raise ValueError("Query must use only the tickets table.")

    aggregate_keywords = ["count(", "avg(", "sum(", "min(", "max("]
    has_aggregate = any(keyword in lowered for keyword in aggregate_keywords)

    if not has_aggregate and " limit " not in lowered:
        cleaned_sql = f"{cleaned_sql} LIMIT 50"

    return cleaned_sql


def extract_json(text: str) -> dict[str, Any]:
    cleaned = text.strip()

    cleaned = cleaned.replace("```json", "")
    cleaned = cleaned.replace("```", "")
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    if start == -1:
        raise ValueError(f"LLM response did not contain JSON. Response: {cleaned}")

    decoder = json.JSONDecoder()

    try:
        parsed, _ = decoder.raw_decode(cleaned[start:])
        if not isinstance(parsed, dict):
            raise ValueError("LLM JSON response was not an object.")
        return parsed
    except json.JSONDecodeError as exc:
        raise ValueError(f"Could not parse JSON from LLM response: {cleaned}") from exc


def generate_sql(question: str) -> str:
    schema = get_table_schema()

    prompt_template = load_prompt(SQL_PROMPT_PATH)
    system_prompt = prompt_template.replace("{schema}", schema)

    client = get_groq_client()

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
        ],
    )

    content = response.choices[0].message.content
    parsed = extract_json(content)

    if "sql" not in parsed:
        raise ValueError(f"LLM response JSON does not contain a SQL field: {parsed}")

    return validate_sql(parsed["sql"])


def format_answer(question: str, sql: str, rows: list[dict[str, Any]]) -> str:
    system_prompt = load_prompt(ANSWER_PROMPT_PATH)

    payload = {
        "question": question,
        "sql": sql,
        "rows": rows[:20],
        "row_count": len(rows),
    }

    client = get_groq_client()

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(payload, default=str)},
        ],
    )

    return response.choices[0].message.content.strip()


def process_question(question: str) -> dict[str, Any]:
    sql = generate_sql(question)
    rows = execute_select_query(sql)
    answer = format_answer(question, sql, rows)

    return {
        "question": question,
        "sql": sql,
        "rows": rows,
        "answer": answer,
    }