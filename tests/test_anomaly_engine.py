from app.anomaly_engine import detect_anomalies
from app.database import load_csv_to_sqlite


def test_detect_anomalies_returns_expected_keys():
    load_csv_to_sqlite()

    result = detect_anomalies()

    assert "summary" in result
    assert "high_priority_unresolved_24h" in result
    assert "long_resolution_time" in result
    assert "slow_first_response" in result


def test_anomaly_summary_contains_counts():
    load_csv_to_sqlite()

    result = detect_anomalies()
    summary = result["summary"]

    assert "high_priority_unresolved_24h" in summary
    assert "long_resolution_time" in summary
    assert "slow_first_response" in summary