# Consumer Spending Forecasting

CS 439 course project. The goal is to investigate whether consumer sentiment, inflation,
unemployment, and interest rates improve one-month-ahead forecasts of U.S. real
personal consumption expenditures (PCE) growth beyond past spending alone.

Using monthly FRED data, I explore spending trends, build lagged predictors, and
compare a persistence baseline, Ridge regression, and XGBoost. Models are evaluated
chronologically on 2019–2022 validation data. 2023 onward is reserved for testing.

**Monthly spending growth** - Historical changes in real PCE, including the sharp
swings in 2020. See [data preparation and EDA](notebooks/01_data_collection_eda.ipynb).

![Monthly real PCE growth, showing the sharp decline and rebound in 2020](reports/figures/monthly_pce_growth.png)

**Forecast comparison** - Actual versus predicted growth during validation.
See [baseline and regression models](notebooks/02_baseline_models.ipynb) for the
methods and results.

![Actual monthly PCE growth compared with persistence, Ridge, and XGBoost predictions on 2019–2022 validation data](reports/figures/validation_forecasts.png)
