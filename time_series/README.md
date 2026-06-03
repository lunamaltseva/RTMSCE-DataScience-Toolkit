> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# time_series/

For data that has a Date column.

| Script | When to use |
|---|---|
| `time_series_plot.py` | Just plot the values over time, with a smoothed line. |
| `moving_average.py` | Compare several smoothing windows on the same chart. |
| `year_over_year.py` | One line per year, on the same Jan-Dec axis. Is this year on track? |
| `decomposition.py` | Break the series into trend + seasonal + leftover noise. |
| `autocorrelation.py` | ACF / PACF plots. Use these to choose ARIMA settings. |
| `anomaly_detection.py` | Flag points that are unusually high or low for their neighborhood. |
| `exponential_smoothing.py` | Holt-Winters forecast. Handles trend + seasonality. |
| `arima_forecast.py` | Classic statistical forecaster with a confidence band. |

If you just need a forecast: start with `exponential_smoothing.py`. Open `arima_forecast.py` when you have noticeable autocorrelation or need confidence intervals.

The advanced scripts need `statsmodels` (in `requirements.txt`).
