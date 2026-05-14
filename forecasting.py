"""Rolling forecasting: YTD actuals + Holt-Winters projection for future months."""
from __future__ import annotations

import pandas as pd

try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    HAS_STATSMODELS = True
except ImportError:
    HAS_STATSMODELS = False


def monthly_series(
    fact: pd.DataFrame, account_category: str, value_col: str = "actual"
) -> pd.Series:
    df = fact[fact.account_category == account_category].copy()
    df["period"] = pd.to_datetime(df["period"]) + pd.offsets.MonthEnd(0)
    s = df.groupby("period")[value_col].sum().sort_index()
    return s


def forecast_next(series: pd.Series, periods: int = 6) -> pd.DataFrame:
    """Forecast next `periods` months with 95% confidence bands."""
    if len(series) == 0:
        return pd.DataFrame(columns=["period", "forecast", "lower_95", "upper_95"])

    future_idx = pd.date_range(
        series.index[-1] + pd.offsets.MonthEnd(1), periods=periods, freq="ME"
    )

    if HAS_STATSMODELS and len(series) >= 8:
        try:
            model = ExponentialSmoothing(
                series, trend="add", seasonal=None, initialization_method="estimated"
            )
            fit = model.fit(optimized=True)
            forecast = fit.forecast(periods)
            resid_std = (series - fit.fittedvalues).std()
            return pd.DataFrame({
                "period": future_idx,
                "forecast": forecast.values,
                "lower_95": forecast.values - 1.96 * resid_std,
                "upper_95": forecast.values + 1.96 * resid_std,
            })
        except Exception:
            pass

    # Fallback: linear extrapolation
    if len(series) < 2:
        return pd.DataFrame(columns=["period", "forecast", "lower_95", "upper_95"])
    x = (series.index - series.index[0]).days.values.astype(float)
    y = series.values.astype(float)
    slope = (y[-1] - y[0]) / (x[-1] - x[0]) if x[-1] != x[0] else 0.0
    future_x = (future_idx - series.index[0]).days.values.astype(float)
    fc_vals = y[-1] + slope * (future_x - x[-1])
    resid_std = y.std() if len(y) > 1 else 0.0
    return pd.DataFrame({
        "period": future_idx,
        "forecast": fc_vals,
        "lower_95": fc_vals - 1.96 * resid_std,
        "upper_95": fc_vals + 1.96 * resid_std,
    })


def rolling_forecast(
    fact: pd.DataFrame, cutoff_period=None, horizon: int = 6
) -> dict[str, dict]:
    """YTD actuals through `cutoff_period` + forecast for remaining periods.

    Returns a nested dict: {label: {"actuals", "budget", "forecast"}} for
    revenue / cogs / opex.
    """
    fact = fact.copy()
    fact["period"] = pd.to_datetime(fact["period"]) + pd.offsets.MonthEnd(0)
    if cutoff_period is None:
        cutoff_period = fact["period"].max()
    elif isinstance(cutoff_period, str):
        cutoff_period = pd.to_datetime(cutoff_period + "-01") + pd.offsets.MonthEnd(0)

    out: dict[str, dict] = {}
    for label, cat in [("revenue", "Revenue"), ("cogs", "COGS"), ("opex", "OpEx")]:
        actuals = monthly_series(fact[fact.period <= cutoff_period], cat, "actual")
        budget = monthly_series(fact, cat, "budget")
        fc = forecast_next(actuals, periods=horizon)
        out[label] = {"actuals": actuals, "budget": budget, "forecast": fc}
    return out
