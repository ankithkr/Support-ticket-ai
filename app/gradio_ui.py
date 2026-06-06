import pandas as pd
import gradio as gr

from app.anomaly_engine import detect_anomalies
from app.database import get_basic_stats
from app.query_engine import process_question


EXAMPLE_QUESTIONS = [
    "How many tickets are currently open?",
    "Which agent has the lowest average customer rating?",
    "Show me all Critical tickets not resolved within 12 hours.",
    "What is the average customer rating for Technical category tickets?",
    "Which agent resolved the most tickets?",
]


def ask_question(question: str):
    if not question or not question.strip():
        return "Please enter a question.", "", pd.DataFrame()

    try:
        result = process_question(question.strip())
        rows = result.get("rows", [])

        dataframe = pd.DataFrame(rows)

        return result["answer"], result["sql"], dataframe

    except Exception as exc:
        return f"Error: {str(exc)}", "", pd.DataFrame()


def load_anomaly_report():
    try:
        result = detect_anomalies()
        summary = result["summary"]

        summary_text = f"""
### Anomaly Summary

| Anomaly Type | Count |
|---|---:|
| High/Critical unresolved > 24h | {summary["high_priority_unresolved_24h"]} |
| Long resolution time | {summary["long_resolution_time"]} |
| Slow first response | {summary["slow_first_response"]} |

Generated at: `{summary["generated_at"]}`
"""

        high_priority_df = pd.DataFrame(result["high_priority_unresolved_24h"])
        long_resolution_df = pd.DataFrame(result["long_resolution_time"])
        slow_response_df = pd.DataFrame(result["slow_first_response"])

        return summary_text, high_priority_df, long_resolution_df, slow_response_df

    except Exception as exc:
        return f"Error: {str(exc)}", pd.DataFrame(), pd.DataFrame(), pd.DataFrame()


def load_dashboard():
    try:
        stats = get_basic_stats()

        total_tickets = stats["total_tickets"]

        status_df = pd.DataFrame(stats["tickets_by_status"])
        priority_df = pd.DataFrame(stats["tickets_by_priority"])
        agent_rating_df = pd.DataFrame(stats["avg_rating_by_agent"])

        summary_text = f"""
### Overview

Total tickets in dataset: **{total_tickets}**
"""

        return summary_text, status_df, priority_df, agent_rating_df

    except Exception as exc:
        return f"Error: {str(exc)}", pd.DataFrame(), pd.DataFrame(), pd.DataFrame()


def create_gradio_app():
    with gr.Blocks(title="AI Ticket Assistant") as demo:
        gr.Markdown(
            """
# AI Ticket Assistant

Ask natural-language questions about customer support tickets, inspect generated SQL,
review anomaly reports, and view dashboard metrics.
"""
        )

        with gr.Tab("Ask a Question"):
            gr.Markdown(
                """
### Natural Language Query

The system converts your question into SQL using Groq Llama 3.3 70B,
executes it against SQLite, and returns a grounded answer.
"""
            )

            question = gr.Textbox(
                label="Question",
                placeholder="Example: How many tickets are currently open?",
                lines=2,
            )

            with gr.Row():
                submit_button = gr.Button("Ask", variant="primary")
                clear_button = gr.ClearButton()

            gr.Examples(
                examples=EXAMPLE_QUESTIONS,
                inputs=question,
            )

            answer = gr.Textbox(
                label="Answer",
                lines=4,
                interactive=False,
            )

            generated_sql = gr.Code(
                label="Generated SQL",
                language="sql",
            )

            result_table = gr.Dataframe(
                label="Query Result Rows",
                interactive=False,
                wrap=True,
            )

            submit_button.click(
                fn=ask_question,
                inputs=question,
                outputs=[answer, generated_sql, result_table],
            )

            clear_button.add(
                [
                    question,
                    answer,
                    generated_sql,
                    result_table,
                ]
            )

        with gr.Tab("Anomaly Report"):
            gr.Markdown(
                """
### Rule-Based Anomaly Detection

This report flags operational risks using deterministic rules:

- High/Critical unresolved tickets older than 24 hours
- Resolution time greater than 2x the category average
- First response time greater than 8 hours
"""
            )

            anomaly_button = gr.Button("Generate Anomaly Report", variant="primary")

            anomaly_summary = gr.Markdown()

            gr.Markdown("### High/Critical Unresolved > 24h")
            high_priority_table = gr.Dataframe(
                interactive=False,
                wrap=True,
            )

            gr.Markdown("### Long Resolution Time")
            long_resolution_table = gr.Dataframe(
                interactive=False,
                wrap=True,
            )

            gr.Markdown("### Slow First Response")
            slow_response_table = gr.Dataframe(
                interactive=False,
                wrap=True,
            )

            anomaly_button.click(
                fn=load_anomaly_report,
                inputs=None,
                outputs=[
                    anomaly_summary,
                    high_priority_table,
                    long_resolution_table,
                    slow_response_table,
                ],
            )

        with gr.Tab("Dashboard"):
            gr.Markdown(
                """
### Dataset Overview

Quick operational metrics from the ticket dataset.
"""
            )

            dashboard_button = gr.Button("Refresh Dashboard", variant="primary")

            dashboard_summary = gr.Markdown()

            gr.Markdown("### Tickets by Status")
            status_table = gr.Dataframe(
                interactive=False,
                wrap=True,
            )

            gr.Markdown("### Tickets by Priority")
            priority_table = gr.Dataframe(
                interactive=False,
                wrap=True,
            )

            gr.Markdown("### Average Rating by Agent")
            agent_rating_table = gr.Dataframe(
                interactive=False,
                wrap=True,
            )

            dashboard_button.click(
                fn=load_dashboard,
                inputs=None,
                outputs=[
                    dashboard_summary,
                    status_table,
                    priority_table,
                    agent_rating_table,
                ],
            )

        gr.Markdown(
            """
---

API docs are available at `/docs`.
"""
        )

    return demo