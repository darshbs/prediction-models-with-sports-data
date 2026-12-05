# Prediction Models with Sports Data

## Cricket Batter Runs Prediction (men's T20 Internationals)

Can we predict how many runs a batter will score in their **next T20 International innings** from their recent form, the venue and the opposition?

This repository holds the code, data and results for my M.Sc. Data Science capstone (MDS6208, MAHE), based on the Coursera course **Prediction Models with Sports Data** (University of Michigan). The project applies **Elastic Net, XGBoost and CatBoost** and judges them the way the course teaches: on a *later* period than they were trained on, and against simple benchmarks.

## Key findings

Test period: **2 Jan 2025 to 2 Dec 2026 (8,874 innings)**. Lower MAE/RMSE is better.

| Forecast | MAE | RMSE | R² |
|---|---|---|---|
| Benchmark: training mean | 16.09 | 20.94 | -0.005 |
| Benchmark: career average | 14.50 | 19.93 | 0.091 |
| Benchmark: last-5 average | 15.39 | 21.22 | -0.032 |
| Elastic Net | 14.60 | 19.71 | 0.110 |
| XGBoost | 14.82 | 19.96 | 0.088 |
| **CatBoost** | **14.54** | **19.68** | **0.113** |

- **The gains are real but small.** CatBoost and Elastic Net beat the best benchmark (the career average) on RMSE by about a quarter of a run; a paired bootstrap puts CatBoost's gain at roughly 0.24 runs (95% interval about -0.33 to -0.15). XGBoost did not beat it.
- **A batter's usual batting position is the strongest predictor**, followed by career average, record at the venue, team and opposition.
- **Short-term form is mostly noise.** The last-5-innings average alone is *worse* than predicting the overall mean; longer windows carry the signal.
- **One T20 innings is very hard to predict.** Even the best model explains only about 11% of the variation. The median innings is 9 runs.

![Model comparison](figures/fig2_model_comparison.png)
![Feature importance](figures/fig3_importance.png)

## Approach

1. **Data.** Ball-by-ball records of 3,660 men's T20 Internationals (2005 to 2026) converted to one row per batter innings: 58,824 rows, 4,459 batters.
2. **Cleaning.** 244 venue spellings merged into 240 grounds; only batters with at least 15 earlier T20I innings are modelled (23,195 innings).
3. **Features built from earlier matches only.** Last 3/5/10 innings averages, career average, average at the venue and against the opposition (shrunk toward the career average), usual batting position, strike rate, and the earlier scoring of the ground, opposition and team. Every feature is shifted by one innings so nothing from the match being predicted leaks in, and the notebook checks this by recomputing a feature the slow way on 200 random rows.
4. **Chronological split.** Train before 2024, tune on 2024, test from 2025 onward. Final models are refit on train + validation before scoring the test period.
5. **Models.** Elastic Net (interpretable), XGBoost and CatBoost (non-linear; CatBoost handles venue, opposition and team natively), each tuned on the validation year.
6. **Evaluation.** MAE, RMSE and R², against three benchmarks, plus a paired bootstrap on the RMSE difference.

## Repository contents

| File | What it is |
|---|---|
| `cricket_runs_prediction.ipynb` | The full analysis, already run: cleaning, features, models, results, figures |
| `build_t20.py` | Converts the raw Cricsheet JSON files into the batter-innings table |
| `t20i_batter_innings.csv` | The batter-innings dataset produced by `build_t20.py` (58,824 rows) |
| `model_results.csv` | Test-period results table (the table above) |
| `figures/` | Figures produced by the notebook |
| `requirements.txt` | Python packages needed |

## How to reproduce

**Quick path (uses the CSV in this repo):**

```bash
pip install -r requirements.txt
jupyter notebook cricket_runs_prediction.ipynb     # then Kernel > Restart & Run All
```

**From the raw data (optional):**

1. Download the *T20 internationals* JSON zip from [cricsheet.org/downloads](https://cricsheet.org/downloads/) and unzip it into a folder named `t20/` next to `build_t20.py`.
2. Run `python build_t20.py`. This rewrites `t20i_batter_innings.csv`.
3. Run the notebook as above.

The raw Cricsheet files are not stored in this repository because of their size. Note that Cricsheet updates its archive over time, so a fresh download may include newer matches than the ones used here (data to 2 Dec 2026).

Developed and tested with Python 3.12, pandas 3.0, scikit-learn 1.9, XGBoost 3.4 and CatBoost 1.2. The random seeds are fixed, so results should reproduce on the same data.

## Data source and licence

Match data come from [Cricsheet](https://cricsheet.org/) and are licensed under the Open Data Commons Attribution License (ODC-By); please credit Cricsheet if you reuse the data. Cricsheet withholds matches involving the Afghanistan men's team, so those matches are not in the dataset.

## Limitations

- Single-innings runs are extremely noisy, so R² stays near 0.1 for every model.
- The data mix established and newer international teams, whose playing standards differ.
- Actual batting position is only known during the match, so the model uses the average position over the previous five innings as a proxy for role.
- The shrinkage constant for venue and opposition averages (K = 5) was fixed, not tuned.
- The test period is one block of about two years.
- These models are not suitable for betting decisions: they explain only a small part of a batter's next score.

## Author

Darshan, M.Sc. Data Science, Manipal Academy of Higher Education (MAHE).
GitHub: [darshbs](https://github.com/darshbs) | LinkedIn: [saidarshanbalaji](https://www.linkedin.com/in/saidarshanbalaji)
