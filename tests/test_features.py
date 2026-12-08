import pandas as pd
import pytest

from energy_pipeline.features import build_daily_features, make_target, time_split


def daily_table():
    return pd.DataFrame(
        {
            "date": pd.date_range("2025-01-01", periods=30, freq="D"),
            "mean_mw": [3000 + 10 * i for i in range(30)],
            "mean_temperature_c": [10.0] * 30,
        }
    )


def test_build_daily_features_lags():
    table = build_daily_features(daily_table())

    first = table.iloc[0]

    assert str(first["date"].date()) == "2025-01-08"
    assert first["mean_mw_lag1"] == 3060
    assert first["mean_mw_lag7"] == 3000


def test_time_split_is_chronological():
    table = build_daily_features(daily_table())

    train, test = time_split(table, test_days=5)

    assert train["date"].max() < test["date"].min()


def test_make_target_rejects_single_class():
    table = build_daily_features(daily_table())

    train, test = time_split(table, test_days=5)

    with pytest.raises(ValueError, match="only one class"):
        make_target(train, test)
