from datetime import UTC, datetime

import pandas as pd

from energy_pipeline.monitoring import completeness, failed_checks, freshness


def hourly(start: str, hours: int) -> pd.DataFrame:
    return pd.DataFrame(
        {"timestamp": pd.date_range(start, periods=hours, freq="1h", tz="UTC")}
    )


def test_freshness_ok_when_recent():
    table = hourly("2026-01-01", 24)
    result = freshness(table, now=datetime(2026, 1, 2, 11, 0, tzinfo=UTC))
    assert result["age_hours"] == 12.0
    assert result["ok"]
    
def test_freshness_fails_when_stale():
    table = hourly("2026-01-01", 24)
    result = freshness(table, now=datetime(2026, 1, 10, 23, 0, tzinfo=UTC))

    assert result["age_hours"] == 216.0
    assert not result["ok"]
    
def test_completeness_detects_missing_hours():
    table = hourly("2026-01-01", 40 * 24)
    table = table.drop(index=range(840, 888))

    result = completeness(table)

    assert result["expected_hours"] == 720
    assert result["missing_hours"] == 48
    assert not result["ok"]
    
def test_failed_checks():
    summary = {
        "freshness": {"ok": False, "age_hours": 216.0},
        "completeness": {"ok": True},
        "drift": {"temperature_c": {"drifted": False}},
    }

    assert len(failed_checks(summary)) == 1

    summary["freshness"]["ok"] = True
    summary["drift"]["temperature_c"]["drifted"] = True

    assert failed_checks(summary) == []