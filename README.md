# Consumer Spending Forecasting

CS 439 course project: can consumer sentiment, inflation, unemployment, and interest rates improve one-month-ahead forecasts of U.S. real personal consumption expenditures (PCE) growth beyond past spending alone?

Three notebooks take the included monthly FRED snapshots from quality checks and feature engineering to chronological validation and a final five-model test. The target is monthly growth in percent, not annualized. MAE and RMSE measure errors in **percentage points (pp)**.

## Final results

The reserved test contains **44 scored months from January 2023 to October 2026**. December 2025 and January 2026 have incomplete predictors and are excluded by Notebook 01's existing complete-case rule.

| Model | Predictors | Test MAE (pp) | Test RMSE (pp) |
| --- | ---: | ---: | ---: |
| Ridge: spending | 9 | 0.253 | 0.329 |
| XGBoost: all features | 17 | 0.301 | 0.459 |
| Persistence baseline | 1 | 0.348 | 0.520 |
| Ridge: all features | 17 | 0.882 | 0.964 |
| Ridge: spending + macro | 15 | 1.036 | 1.101 |

Spending-only Ridge has the lowest observed test error. Sentiment reduces macro Ridge's RMSE by 12.5%, but full-feature Ridge still performs worse than spending-only Ridge. XGBoost was selected on validation and remains the preselected model; the test ranking is reported without retuning. See [Notebook 03](notebooks/03_model_comparison.ipynb) for the three figures, residual analysis, period comparisons, and interpretation.

![Final test MAE and RMSE for the five models](reports/notebook03/figures/test_model_comparison.png)

## Set up from a fresh clone

Install [Git](https://git-scm.com/downloads) and a Conda distribution such as [Miniforge](https://github.com/conda-forge/miniforge). On Windows, use the Miniforge/Conda prompt so `conda` is available. Then run these commands from the repository root:

```bash
git clone https://github.com/navi1121/consumer-spending-forecasting.git
cd consumer-spending-forecasting
conda env create -f environment.yml
conda activate consumer-spending
python -m pip check
python scripts/run_notebooks.py
```

If you downloaded GitHub's ZIP instead, extract it and open a terminal in the directory containing `environment.yml`. Start at `conda env create`.

[environment.yml](environment.yml) specifies Python 3.12.10 and installs the pinned libraries in [requirements.txt](requirements.txt): NumPy, pandas, SciPy, scikit-learn, XGBoost, Matplotlib, seaborn, IPython, and the Jupyter tools. The environment uses CPU training; no GPU or FRED API key is needed. Internet access is needed for installation; notebook execution reads the local CSVs. See the [Conda environment command](https://docs.conda.io/projects/conda/en/stable/commands/env/create.html) for installation options.

The runner executes each notebook in a fresh kernel using the same Python interpreter that launches the script. It saves executed notebooks and regenerates the processed data, metrics, predictions, manifests, and figures. It stops on the first failed cell. Existing generated outputs are overwritten; raw CSVs are read only.

### Run interactively

After activating the environment:

```bash
python -m ipykernel install --user --name consumer-spending --display-name "Python (consumer-spending)"
python -m jupyterlab
```

Open the notebooks below, select **Python (consumer-spending)**, and use **Restart Kernel and Run All Cells** in order. Open Jupyter from the repository root; the notebooks also work when their working directory is `notebooks/`.

### Python without Conda

Use Python **3.12** (tested with 3.12.10) and create a local environment. On Windows PowerShell, no activation script is required:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/run_notebooks.py
```

On macOS/Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python scripts/run_notebooks.py
```

The full pipeline was executed on Windows with Python 3.12.10 and these pinned libraries. Conda is not installed on the verification machine, so the Conda file was checked for consistency but its environment creation was not executed. Core package versions are pinned; indirect dependencies and platform math libraries can still vary. The final manifest records the versions and input hashes used for the saved results.

## Notebook run order

| Order | Notebook | Produces |
| --- | --- | --- |
| 1 | [Data collection and EDA](notebooks/01_data_collection_eda.ipynb) | Quality checks, lagged features, and four files in `data/processed/` |
| 2 | [Baseline models](notebooks/02_baseline_models.ipynb) | 2019-2022 validation, four Ridge configurations, fixed XGBoost, and the frozen handoff in `reports/notebook02/` |
| 3 | [Final model comparison](notebooks/03_model_comparison.ipynb) | Five-model test metrics, three figures, residuals, research conclusions, and reproducibility records |

Notebook 02 tries Ridge alphas `0.1, 1, 10, 100` within each feature group. Its short fourth experiment adds all 17 predictors; sentiment-only Ridge remains a validation ablation. Notebook 03 compares persistence, spending Ridge, spending + macro Ridge, full Ridge, and XGBoost with the saved settings.

For later reruns, `python scripts/run_notebooks.py --notebooks 2 3` repeats validation and testing. Use `--notebooks 3` only when the Notebook 01 and 02 artifacts are current. If you change raw data or feature construction, rerun **all three**. Notebook 03 rejects a mismatched saved handoff.

## Data and forecast timing

The five source snapshots are included in `data/`; retain them to reproduce the reported numbers. Notebook 01 reads these exact filenames and expects two columns, `observation_date` and the series ID, with monthly dates in `YYYY-MM-DD` format. Missing values may be blank or `.`.

| File / FRED series | Measure |
| --- | --- |
| [PCEC96](https://fred.stlouisfed.org/series/PCEC96) / `PCEC96.csv` | Real personal consumption expenditures |
| [CPIAUCSL](https://fred.stlouisfed.org/series/CPIAUCSL) / `CPIAUCSL.csv` | Consumer price index |
| [UNRATE](https://fred.stlouisfed.org/series/UNRATE) / `UNRATE.csv` | Unemployment rate |
| [FEDFUNDS](https://fred.stlouisfed.org/series/FEDFUNDS) / `FEDFUNDS.csv` | Effective federal funds rate |
| [UMCSENT](https://fred.stlouisfed.org/series/UMCSENT) / `UMCSENT.csv` | University of Michigan consumer sentiment |

The aligned source panel covers January 2007-October 2026. After feature warm-up and incomplete-row exclusions, the modeling table has 222 rows and 17 predictors. The source files do not record their original download date or historical revision vintage. To replace a missing file, download a monthly CSV from its linked FRED series page, preserve the series' native units and monthly frequency, and use the required headers. A fresh download can contain revisions or a longer history and **will not necessarily reproduce these numbers**; rerun the full pipeline and use the newly generated results.

For a forecast at the end of month `t`, predict growth in `t+1` using observations from `t-1` or earlier. The one-month publication allowance applies to training labels as well as predictors:

- **Validation:** fit once on 129 eligible pre-2019 rows, hold back the December 2018 label, and score January 2019-December 2022.
- **Test:** freeze model choices, refit once on 177 eligible pre-test rows through November 2022, hold back the December 2022 label, and score available 2023+ rows. Predictors update monthly; model parameters stay fixed.
- Scaling is learned only from fitting rows. The shuffled split in Notebook 02 is a separate diagnostic and does not select models.

This is a historical snapshot evaluation, not a real-time-vintage backtest. Release dates are approximated, source data may be revised, and Notebook 01 explored the full sample. Small samples and the 2020 shocks limit claims about stability and causality. The original proposal's expanding-window evaluation remains a future extension; this submission uses a fixed refit policy.

## Generated files

| Location | Contents |
| --- | --- |
| `data/processed/` | Clean monthly panel, training table, feature dictionary, and timing metadata |
| `reports/notebook02/` | Validation metrics/predictions, all 16 Ridge tuning trials, split assignments, model settings, and random-split diagnostic |
| `reports/notebook03/test_metrics.csv` | MAE, RMSE, sample size, validation-selection flag, and improvement over persistence |
| `reports/notebook03/test_predictions.csv` | All 220 model-month forecasts, actuals, residuals, and absolute errors |
| `reports/notebook03/residual_summary.csv`, `worst_months.csv` | Bias/correlation by model and five worst months for the validation-selected model |
| `reports/notebook03/annual_metrics.csv`, `period_metrics.csv` | Annual test errors and descriptive validation/test period comparisons |
| `reports/notebook03/refit_assignments.csv` | Every row's final role and assumed label-availability date |
| `reports/notebook03/run_manifest.json` | Frozen settings, input/output hashes, package versions, missing test months, and evaluation policy |
| `reports/notebook03/figures/` | Exactly three PNGs: forecasts, MAE/RMSE comparison, and selected-model residuals |

The notebooks check timing and split boundaries, verify feature lists, and recalculate exported scores from saved predictions. The proposal and interim-report PDFs describe earlier milestones; the executed notebooks and CSVs contain the final results.

## Troubleshooting

- **`conda` not found:** reopen the Conda/Miniforge prompt, or use the Python-only instructions above.
- **Missing packages or the wrong kernel:** activate `consumer-spending`, run `python -m pip check`, and use the named kernel or the provided runner. Do not install packages into an unrelated Python environment.
- **Missing processed files or a hash mismatch:** run `python scripts/run_notebooks.py` from the project root to rebuild the handoff in order.
- **XGBoost DLL error on Windows:** install the Visual C++ Redistributable required by the [XGBoost installation guide](https://xgboost.readthedocs.io/en/release_3.0.0/install.html), then restart the kernel. On macOS, follow that guide's OpenMP instructions if `libomp` is missing.
- **An environment with this name already exists:** use `conda activate consumer-spending` and `python -m pip install -r requirements.txt`, or create a separate copy with `conda env create -n consumer-spending-repro -f environment.yml` and activate that name.
