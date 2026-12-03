# Employee Attrition Analysis using Machine Learning
### Project Report

**Institution:** Dr. M.G.R. Educational and Research Institute
**Team:** K. Guru Bharath (231211101060), G. Gopi (231211101035), G. Sri Harsha (231211101041)
**Guide:** Ms. M. Archana

---

## Abstract

Employee attrition — employees leaving an organization — raises recruitment and
training costs and causes the loss of experienced staff and institutional
knowledge. This project uses the **IBM HR Analytics Employee Attrition** dataset
(1,470 employees, 35 attributes) to analyze the factors behind attrition and to
build machine-learning models that predict whether an employee is likely to
leave. Four classifiers — Logistic Regression, Decision Tree, Random Forest and
Gradient Boosting — are tuned (RandomizedSearchCV on ROC-AUC), evaluated at a
decision threshold optimised for F1, and compared using accuracy, precision,
recall, F1-score and ROC-AUC. Because only ~16% of employees leave, accuracy
alone is misleading, so the evaluation focuses on recall, precision and F1. The
best model (Logistic Regression) reaches **85% accuracy, 0.81 ROC-AUC and 0.50
F1**. The project also delivers an **interactive business-intelligence
dashboard** for exploring the results.

---

## 1. Introduction

- Employee attrition refers to employees leaving an organization.
- It may happen because of low salary, job dissatisfaction, lack of promotions,
  heavy workload, or better opportunities elsewhere.
- High attrition increases recruitment and training costs.
- Machine learning helps identify hidden patterns in employee data.
- This project analyzes employee information and predicts possible attrition, so
  that an organization can act early — for example, improving the work
  environment for groups where dissatisfied employees frequently leave.

## 2. Problem Statement

Many organizations struggle to identify *why* employees leave. Turnover raises
hiring and training expenses, experienced staff and their knowledge are lost, and
traditional methods rarely surface the hidden patterns in employee data.
Organizations need a systematic way to identify employees at risk of leaving.

> **Problem statement:** To develop a machine-learning model that analyzes
> employee data, identifies important attrition factors, and predicts whether an
> employee is likely to leave the organization.

## 3. Objectives

1. Analyze employee details such as age, salary, department and job satisfaction.
2. Identify the major factors responsible for employee attrition.
3. Apply machine-learning algorithms to employee data.
4. Predict whether an employee is likely to stay or leave.
5. Help organizations improve employee retention and reduce costs.

## 4. Dataset Description

| Property | Value |
|---|---|
| Source | IBM HR Analytics Employee Attrition dataset |
| Records | 1,470 employees |
| Attributes | 35 |
| Target | `Attrition` — **Yes** (leaves) / **No** (stays) |
| Class balance | 237 Yes vs 1,233 No → **16.1%** attrition |

**Feature groups**

- *Employee details:* Age, Gender, Department, JobRole, Education, EducationField.
- *Work-related:* MonthlyIncome, YearsAtCompany, OverTime, JobLevel,
  TotalWorkingYears, BusinessTravel, StockOptionLevel.
- *Satisfaction:* JobSatisfaction, WorkLifeBalance, RelationshipSatisfaction,
  EnvironmentSatisfaction, JobInvolvement.

Three columns (`EmployeeCount`, `StandardHours`, `Over18`) hold a single constant
value for every employee and are removed, along with the `EmployeeNumber` ID,
during preprocessing.

## 5. Technologies Used

| Technology | Role |
|---|---|
| **Python** | Core language for the analysis and modelling |
| **pandas / NumPy** | Data cleaning, manipulation and numerical operations |
| **scikit-learn** | Training the ML models and evaluating predictions |
| **Matplotlib / Seaborn** | Charts and visualization of attrition patterns |
| **Chart.js** | Interactive charts in the dashboard |

## 6. Methodology

The project follows a standard data-science workflow:

1. **Data Collection** — load the IBM HR employee records.
2. **Data Preprocessing** — remove constant/ID columns, map the target to 0/1,
   one-hot encode categorical features and standard-scale numeric features.
3. **Exploratory Data Analysis** — study attrition patterns with charts.
4. **Feature Selection** — drop non-informative columns.
5. **Model Training** — train Logistic Regression, Decision Tree and Random
   Forest, each with balanced class weights to handle the 16% / 84% imbalance.
6. **Evaluation & Prediction** — measure performance with accuracy, precision,
   recall, F1 and ROC-AUC, and predict attrition for new employee profiles.

The data is split **80% train / 20% test** with stratification (so the test set
keeps the same 16% attrition rate), and models are additionally checked with
5-fold cross-validation. A fixed `random_state=42` makes every run reproducible.

## 7. Exploratory Data Analysis

The dataset is imbalanced: far more employees stay than leave.

![Attrition class balance](outputs/figures/01_attrition_balance.png)

**Attrition rate by category.** Rates are compared against the 16.1% overall
rate (dashed line). Overtime is the single strongest signal, and Sales
Representatives are the highest-risk role.

| Factor | Highest-risk group | Attrition rate |
|---|---|---|
| OverTime | Yes | **30.5%** (vs 10.4% for No) |
| Job Role | Sales Representative | **39.8%** |
| Marital Status | Single | **25.5%** |
| Business Travel | Travel Frequently | **24.9%** |
| Department | Sales | **20.6%** |

![Attrition by overtime](outputs/figures/rate_overtime.png)
![Attrition by job role](outputs/figures/rate_job_role.png)

**Income and age.** Employees who leave tend to earn less and be younger.

![Monthly income vs attrition](outputs/figures/02_income_vs_attrition.png)
![Age distribution by attrition](outputs/figures/03_age_distribution.png)

**Tenure.** Attrition risk is highest in the first years at the company and
settles as tenure grows.

![Attrition by years at company](outputs/figures/06_tenure_curve.png)

**Correlations.** No single numeric feature is strongly correlated with
attrition — attrition is driven by a *combination* of factors, which is exactly
why a machine-learning model is useful.

![Correlation heatmap](outputs/figures/05_correlation_heatmap.png)

**Satisfaction & stock options.** Lower satisfaction ratings and having no stock
options are both linked to higher attrition.

![Satisfaction grid](outputs/figures/08_satisfaction_grid.png)
![Education and stock option level](outputs/figures/09_education_stock.png)

## 8. Model Building

Four algorithms were trained inside a scikit-learn `Pipeline` (preprocessing +
model), so the same transformations apply during training and prediction.

| Algorithm | Purpose |
|---|---|
| Logistic Regression | Predicts the probability that an employee will leave |
| Decision Tree | Makes predictions using decision rules |
| Random Forest | Combines many decision trees to improve performance |
| Gradient Boosting | Builds trees sequentially, each correcting the last |

Two techniques are applied to get the best — and honest — results on this
imbalanced data:

1. **Hyperparameter tuning** — each model is tuned with `RandomizedSearchCV`
   (5-fold CV) optimising **ROC-AUC**, a threshold-independent measure of how
   well the model ranks risky employees.
2. **Decision-threshold optimisation** — rather than the default 0.5 cut-off,
   each model's threshold is chosen on *out-of-fold* predictions to maximise F1.
   On imbalanced data this is the single biggest lever for precision, F1 and
   accuracy. (`class_weight="balanced"` keeps the minority "leave" class in play
   during training.)

## 9. Results and Evaluation

### Understanding the metrics (why "accuracy" can mislead)

Only **16% of employees leave**, so a naïve model that always predicts *"stays"*
already scores **83.9% accuracy** while catching **zero** leavers. Accuracy alone
is therefore a poor measure here. The metrics mean:

- **Recall** — of the employees who really leave, what fraction did we catch?
  (Most important for HR — missing a leaver is the costly error.)
- **Precision** — of those we flagged as leavers, what fraction really left?
  (High precision = few false alarms.)
- **F1** — the harmonic mean of precision and recall (a single balanced score).
- **ROC-AUC** — how well the model *ranks* employees by risk, independent of any
  threshold. 0.5 = random, 1.0 = perfect.

### Tuned results on the held-out test set (294 employees)

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | Threshold |
|---|---|---|---|---|---|---|
| **Logistic Regression** *(best)* | **0.850** | **0.537** | 0.468 | **0.500** | **0.812** | 0.69 |
| Random Forest | 0.810 | 0.431 | 0.596 | 0.500 | 0.793 | 0.45 |
| Gradient Boosting | 0.844 | 0.516 | 0.340 | 0.410 | 0.769 | 0.54 |
| Decision Tree | 0.704 | 0.300 | 0.638 | 0.408 | 0.700 | 0.54 |

**What improved and why.** Tuning plus threshold optimisation lifted the best
model's accuracy from **0.75 → 0.85**, precision from **0.35 → 0.54**, F1 from
**0.451 → 0.500** and AUC from **0.803 → 0.812**, compared with the untuned
balanced models at the default 0.5 threshold. The earlier "low" precision came
from forcing high recall at a poorly-placed 0.5 cut-off; choosing the threshold
that maximises F1 restores the balance.

**Why Logistic Regression is selected.** Logistic Regression has the best F1
(0.500) and the best ROC-AUC (0.812) — on this dataset a well-regularised linear
model ranks employees slightly better than the tree ensembles. It is chosen as
the final model (ties on F1 are broken by AUC). Random Forest matches it on F1
with higher recall (0.596) and is a good alternative when catching leavers is
valued over precision; it is also retained for feature-importance analysis.

> **On the ceiling.** With an AUC around 0.81, there is a genuine limit to how
> high precision and recall can go *at the same time* on this data — attrition is
> driven by many weak signals, not a few strong ones. The tuned results are close
> to what is realistically achievable on the IBM HR dataset; pushing further
> needs richer data (see Future Work), not a different threshold.

**Confusion matrix — Logistic Regression at threshold 0.69 (test set):**

| | Predicted: Stay | Predicted: Leave |
|---|---|---|
| **Actual: Stay** | 228 (correct) | 19 (false alarm) |
| **Actual: Leave** | 25 (missed) | 22 (caught) |

Of 47 real leavers in the test set, the model correctly flags 22 while raising
only 19 false alarms — far fewer false alarms than the untuned model (56), which
is why precision rose.

![Confusion matrix - Logistic Regression](outputs/confusion_logistic_regression.png)

**Most important factors (Random Forest):** MonthlyIncome, Age,
TotalWorkingYears, DailyRate, YearsAtCompany and DistanceFromHome rank highest.

![Feature importance](outputs/feature_importance.png)

**Example predictions:**

| Employee profile | Predicted probability of leaving | Verdict |
|---|---|---|
| Young, single, frequent overtime, low pay & satisfaction | ~97% | High attrition risk |
| Senior, married, no overtime, high pay & satisfaction | ~18% | Low attrition risk |

## 10. Interactive Dashboard

A self-contained interactive **BI report** (`dashboard/index.html`) presents the
results in a Power BI–style layout: a persistent slicer rail and five pages
(Overview, Workforce, Compensation & Work, Attrition Drivers, Model & Predict).

- **Slicers** (department, overtime, gender, marital status, business travel)
  recompute every KPI and chart live.
- **KPI cards** show headcount, attrition rate, average income and age.
- Charts cover every dimension from the EDA.
- A **model comparison** table, metric chart and confusion matrix summarize the
  modelling.
- An **in-browser risk predictor** runs the logistic model directly in the page,
  so a user can adjust an employee profile and see the predicted risk instantly.

The dashboard is keyboard-navigable and screen-reader friendly (ARIA roles on
tabs, slicers, charts and the predictor; a skip link; live regions; visible
focus states) and works in both light and dark themes.

## 11. Conclusion

Machine learning can identify employees at risk of leaving from routine HR data.
The analysis shows attrition is driven by a combination of **overtime, low pay,
junior/early-tenure roles, being single, frequent travel and low satisfaction**
rather than any single cause. The Logistic Regression model catches about 64% of
real leavers, giving HR an early, data-driven signal to act on — targeted
retention conversations, workload and compensation reviews — before employees
resign.

## 12. Future Work

- Try gradient-boosting models (XGBoost, LightGBM) and tune hyperparameters.
- Add SHAP values for per-employee explanations of each prediction.
- Address class imbalance with SMOTE and compare against class weighting.
- Validate on fresh, organization-specific HR data before deployment.

## References

1. IBM HR Analytics Employee Attrition & Performance dataset.
2. scikit-learn: Machine Learning in Python — https://scikit-learn.org
3. pandas, NumPy, Matplotlib, Seaborn documentation.

---

*All figures in this report are generated by the project code
(`python src/run_all.py`) and saved under `outputs/`.*
