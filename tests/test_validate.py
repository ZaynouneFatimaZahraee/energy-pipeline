import pandas as pd
import pandera
import pytest

from energy_pipeline.validate import validate_hourly


def make_valid_table():
    return pd.DataFrame(
        {
            "timestamp": pd.date_range("2026-01-01", periods=2, freq="h", tz="UTC"),
            "consumption_mw": [3000.0, 3500.0],
            "solar_mw": [100.0, 200.0],
            "wind_mw": [50.0, 60.0],
            "hydro_mw": [200.0, 250.0],
            "thermal_mw": [500.0, 600.0],
            "temperature_c": [10.0, 12.0],
            "wind_kmh": [15.0, 20.0],
            "humidity_pct": [70.0, 75.0],
        }
    )


def test_validate_hourly_accepts_valid_table():
    table = make_valid_table()
    validate_hourly(table)


def test_validate_hourly_rejects_negative_consumption():
    table = make_valid_table()
    table.loc[0, "consumption_mw"] = -40.0

    with pytest.raises(pandera.errors.SchemaErrors):
        validate_hourly(table)
