import pytest

from app.query_engine import validate_sql


def test_valid_select_query():
    sql = validate_sql("SELECT COUNT(*) FROM tickets")

    assert sql.lower().startswith("select")
    assert "tickets" in sql.lower()


def test_limit_added_to_non_aggregate_query():
    sql = validate_sql("SELECT * FROM tickets")

    assert "LIMIT 50" in sql


def test_reject_delete_query():
    with pytest.raises(ValueError):
        validate_sql("DELETE FROM tickets")


def test_reject_drop_query():
    with pytest.raises(ValueError):
        validate_sql("DROP TABLE tickets")


def test_reject_multiple_statements():
    with pytest.raises(ValueError):
        validate_sql("SELECT * FROM tickets; DROP TABLE tickets")


def test_reject_non_tickets_table():
    with pytest.raises(ValueError):
        validate_sql("SELECT * FROM users")