# JalAI academic project report

## Abstract

JalAI is an academic prototype that demonstrates how sensor-like water distribution data can be analyzed for potential leakage, unusual operating conditions, and short-horizon demand. A reproducible synthetic generator supplies the demonstration data. Scikit-learn models are exposed by FastAPI; a Spring Boot application provides application APIs, persistence and a responsive dashboard. It is a decision-support demonstration, not validated municipal equipment.

## Introduction and problem statement

Water utilities must identify losses and manage demand across distributed pipelines. This project demonstrates an accessible software architecture for reviewing simulated pressure, flow and consumption signals and generating advisory indicators. It does not claim deployment or measured impact in an operating utility.

## Objectives

1. Generate reproducible multi-zone synthetic sensor and daily demand records.
2. Compare supervised classifiers for a simulated leakage label.
3. Detect multivariate outliers without treating them as confirmed leaks.
4. Compare baseline and tree-based demand regressors with chronological splits.
5. Integrate models, persistence, APIs and user-facing analytics.

## Background and related work

Supervised classification learns a labeled decision boundary; Isolation Forest isolates unusual observations without training on anomaly labels; regression estimates a continuous demand value. These are standard machine-learning methods, implemented through scikit-learn APIs. This report intentionally makes no unsupported claims about a field dataset. References: Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). “Isolation Forest.” 2008 Eighth IEEE International Conference on Data Mining, pp. 413–422. [DOI: 10.1109/ICDM.2008.17](https://doi.org/10.1109/ICDM.2008.17); [scikit-learn user guide](https://scikit-learn.org/stable/user_guide.html), [scikit-learn metrics guide](https://scikit-learn.org/stable/modules/model_evaluation.html), [FastAPI documentation](https://fastapi.tiangolo.com/), [Spring Boot documentation](https://docs.spring.io/spring-boot/index.html), [MySQL 8 reference manual](https://dev.mysql.com/doc/refman/8.0/en/).

## Methodology and system requirements

Python 3.11, scikit-learn, pandas, FastAPI and Joblib implement data generation, training and inference. Java 17, Spring Boot 3, Spring Data JPA and MySQL implement application services and relational persistence. HTML/CSS/JavaScript with Chart.js implement the dashboard. The local demonstration requires compatible runtimes and MySQL 8.

```mermaid
flowchart TD
  Gen[Synthetic generator] --> CSV[Sensor and daily demand CSV]
  CSV --> Split[Chronological train/test split]
  Split --> Models[Train and compare models]
  Models --> Artifacts[Joblib models and metrics]
  Browser[Dashboard] --> Spring[Spring Boot]
  Spring --> DB[(MySQL)]
  Spring --> API[FastAPI inference]
  API --> Artifacts
```

## Data flow and database

Dashboard scenario requests reach Spring, which saves a simulated reading, sends its measurements and pipeline context to FastAPI, persists the successful classification and creates an alert at the configured risk score. Alert state transitions are OPEN, ACKNOWLEDGED and RESOLVED. Inference failure returns service-unavailable status; it does not generate a fallback prediction.

```mermaid
erDiagram
  ZONES ||--o{ PIPELINES : contains
  PIPELINES ||--o{ SENSOR_READINGS : measures
  SENSOR_READINGS ||--o{ PREDICTIONS : analyzed_as
  PIPELINES ||--o{ ALERTS : raises
  ZONES ||--o{ DEMAND_FORECASTS : forecasts
```

## Dataset

The generator creates 20,000 15-minute observations over five zones and twenty pipeline identifiers and a separate daily dataset. It injects random measurement noise, scenario overlap, small missingness and imbalanced labels. Exact class prevalence is recorded by training because the label draw is probabilistic. Full definitions and limitations are in [DATASET.md](DATASET.md). Synthetic data is not evidence of expected real-world performance.

## Algorithms and implementation

Feature engineering derives flow difference, relative imbalance, pressure deviation and time features. Median imputation/scaling are fit inside pipelines on the training interval. Logistic Regression, Decision Tree and Random Forest compare leak classification. The model with best held-out F1 is selected, with recall and ROC-AUC tie-breakers. Isolation Forest is fit without anomaly labels. Daily demand uses lag-1, shifted seven-day mean, weekday, month, temperature and weekend features. Linear Regression and Random Forest Regression are compared per zone. Recursive forecast predictions update subsequent lag features from generated predictions.

## Experimental results and testing

No scores are included before running the training code. Executing `python training/train_all.py` in `ml-service/training` writes classifier metrics, confusion matrices, candidate scores and per-zone forecast metrics in `ml-service/reports/metrics.json`. The authoring environment lacked a runnable Python 3.11, JDK 17 and Maven installation, so runtime tests could not be executed here. See [BUILD_STATUS.md](../BUILD_STATUS.md). This is an explicit environment limitation, not a passing test report.

## Limitations and future scope

Synthetic assumptions may not represent hydraulic dynamics, sensor faults or utility operating behavior. Classifier probabilities are not calibrated to field frequencies. Risk thresholds are configurable prototype policy. Manual prediction uses visible example historical context. Add field validation, calibration, authentication, migration tooling, persisted forecast integration, time-series cross-validation and operator feedback before operational research.

## Conclusion

JalAI demonstrates an end-to-end, locally oriented pipeline connecting synthetic data, traditional ML models, an HTTP inference API, a Java persistence layer and analytics dashboard. Its outputs are educational alerts for human review, not confirmed leaks or automated infrastructure actions.
