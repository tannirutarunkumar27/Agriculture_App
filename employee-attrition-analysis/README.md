# Employee Attrition Analysis using Machine Learning

Predict which employees are likely to leave an organization, and understand the
factors that drive attrition, using the **IBM HR Analytics Employee Attrition**
dataset (1,470 employees, 35 attributes).

The project follows the full data-science workflow — data collection,
preprocessing, exploratory analysis, model training, evaluation and prediction —
and ships with an **interactive dashboard** for exploring the results.

---

## Problem

Organizations lose money and knowledge when employees leave. Traditional methods
struggle to spot the hidden patterns behind attrition. This project trains a
machine-learning model that analyzes employee data, identifies the most important
attrition factors, and predicts whether an employee is likely to leave
(`Attrition = Yes`) or stay (`Attrition = No`).

## Dataset

| | |
|---|---|
| Source | IBM HR Analytics Employee Attrition dataset |
| Rows | 1,470 employees |
| Columns | 35 (demographics, job, compensation, satisfaction) |
| Target | `Attrition` (Yes / No) |
| Class balance | 237 leavers vs 1,233 stayers (**16.1%** attrition) |

The file lives at `data/HR-Employee-Attrition.csv`. Three constant columns
(`EmployeeCount`, `StandardHours`, `Over18`) and the `EmployeeNumber` ID are
dropped during preprocessing.

## Methodology

1. **Data Collection** — load the HR dataset.
2. **Preprocessing** — drop constant/ID columns, encode the target, one-hot
   encode categoricals, standard-scale numeric features.
3. **Exploratory Data Analysis** — chart attrition patterns by department, role,
   overtime, income, age and satisfaction.
4. **Feature Selection** — remove non-informative columns.
5. **Model Training** — Logistic Regression, Decision Tree, Random Forest, each
   with `class_weight="balanced"` to handle the imbalance.
6. **Evaluation & Prediction** — Accuracy, Precision, **Recall**, F1, ROC-AUC and
   confusion matrices; the best model (by F1) is saved for prediction.

## Results

Metrics on a held-out 20% test set (your numbers will match these with the fixed
`random_state=42`):

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| **Logistic Regression** (best) | 0.752 | 0.349 | **0.638** | **0.451** | 0.803 |
| Decision Tree | 0.786 | 0.379 | 0.532 | 0.443 | 0.653 |
| Random Forest | 0.837 | 0.485 | 0.340 | 0.400 | 0.791 |

> Because only ~16% of employees leave, **recall** (the share of real leavers the
> model correctly catches) matters more than raw accuracy. A model that predicts
> "stays" for everyone would score 84% accuracy but catch zero leavers. Logistic
> Regression gives the best recall/F1 balance here, so it is selected as the final
> model. Random Forest has the highest accuracy and is kept for feature-importance
> analysis.

**Strongest attrition signals (from EDA):** working overtime (30.5% vs 10.4%),
being a Sales Representative (39.8%), frequent business travel (24.9%), being
single (25.5%), low job satisfaction, low income and younger age.

## Interactive dashboard (Power BI–style BI report)

`dashboard/index.html` is a **single self-contained file** — just open it in any
browser (the chart library loads from a CDN, so an internet connection is needed
for the charts). It is laid out like a Power BI report: a persistent **slicer
rail** on the left and five pages via the top tab strip.

- **Slicers** (department, overtime, gender, marital status, business travel)
  recompute every KPI and chart on the fly.
- **Overview** — KPI cards, attrition split (donut), and attrition by department
  and job role.
- **Workforce** — attrition by age, gender, marital status, business travel and
  education field.
- **Compensation & Work** — income band, job level, tenure curve, stock options
  and job satisfaction.
- **Attrition Drivers** — Random Forest feature importance and a ranked
  "highest-risk segments" table.
- **Model & Predict** — model comparison table + chart, the best model's
  confusion matrix, and an **in-browser risk predictor** (a logistic model
  exported from Python runs directly in the page).

The dashboard supports light/dark themes and is accessible: ARIA roles on tabs,
slicers, charts and predictor controls; keyboard navigation; a skip link; live
regions; and visible focus states.

A written **project report** is in [`REPORT.md`](REPORT.md).

## Project structure

```
employee-attrition-analysis/
├── data/
│   └── HR-Employee-Attrition.csv      # IBM HR dataset
├── src/
│   ├── data_preprocessing.py          # load, clean, encode, scale
│   ├── eda.py                         # exploratory charts -> outputs/figures/
│   ├── train_models.py               # train/evaluate 3 models, export data
│   ├── predict.py                    # predict attrition for sample employees
│   ├── build_dashboard.py            # embed data into the dashboard
│   └── run_all.py                    # run the whole pipeline
├── outputs/
│   ├── figures/                      # EDA + confusion matrix + importance PNGs
│   ├── metrics.json                  # model scores
│   └── best_model.joblib             # saved best model
├── dashboard/
│   ├── index.template.html           # dashboard template
│   ├── index.html                    # built, self-contained dashboard
│   ├── dashboard_data.json           # aggregates + model results + predictor
│   └── employees.json                # row-level data for live filtering
├── requirements.txt
├── REPORT.md                         # written project report (with figures)
└── README.md
```

## How to run

```bash
# 1. install dependencies
pip install -r requirements.txt

# 2. run the entire pipeline (EDA -> training -> dashboard)
cd src
python run_all.py
```

Or run the steps individually:

```bash
cd src
python data_preprocessing.py   # sanity-check the data
python eda.py                  # generate EDA charts
python train_models.py         # train & evaluate, save best model
python predict.py              # score two example employees
python predict.py --from-data 5   # score 5 random real employees
python build_dashboard.py      # rebuild dashboard/index.html
```

Then open `dashboard/index.html` in a browser.

## Technologies

Python · pandas · NumPy · scikit-learn · Matplotlib · Seaborn · Chart.js (dashboard)

## Team

Dr. M.G.R. Educational and Research Institute — K. Guru Bharath, G. Gopi,
G. Sri Harsha. Guide: Ms. M. Archana.
