# JalAI interview guide

Follow the staged [placement learning path](PLACEMENT_LEARNING_PATH.md) before attempting the question bank. For local development the app uses MySQL; the public free Render demo activates an in-memory H2 profile, so its demo records reset when the instance sleeps or restarts.

## 30-second introduction

“JalAI is a local academic prototype for water distribution monitoring. I created a reproducible synthetic dataset, trained and compared three leakage classifiers, added Isolation Forest anomaly scoring and seven-day demand forecasting, and served the models through FastAPI. A Spring Boot and MySQL application records readings, predictions and advisory alerts, while a JavaScript dashboard lets a reviewer inspect the results. The data is synthetic, so the project demonstrates the workflow rather than claiming utility-grade accuracy.”

## 60-second explanation

“The dashboard sends simulated readings to a Java 17 Spring Boot API. Spring stores the reading and calls a Python FastAPI service. The ML service engineers flow difference, flow imbalance, pressure deviation and time features, then applies a serialized scikit-learn pipeline. Logistic Regression, a Decision Tree and Random Forest are compared on a chronological holdout; selection is based on F1 with recall and ROC-AUC tie-breakers. An Isolation Forest provides a separate outlier signal, and per-zone regression models create a recursive seven-day demand forecast. Spring persists successful leakage predictions and opens an advisory alert when a transparent rule score reaches the documented threshold. All source data is synthetic and the output requires human review.”

## Workflow and technology choices

The fixed-seed Python generator creates sensor and daily CSV files. Pandas builds features; scikit-learn pipelines perform imputation/scaling and training; Joblib serializes trained artifacts. FastAPI validates JSON and serves inference. Spring Boot provides the application layer, JPA persistence and JSON APIs. Java calls Python over HTTP because the Python ML ecosystem and Java application ecosystem serve different roles. MySQL stores the relational zone/pipeline/reading/prediction/alert data. HTML/CSS/JavaScript with Chart.js render the UI. MySQL is configured by environment variables; no credential belongs in source control.

Preprocessing is fit only on the chronological training subset. The classifier's model probability is distinct from the application risk score. The score adds bounded contributions from probability, flow imbalance, pressure deviation and age; risk bands are documented in `ML_EXPLANATION.md`. Anomaly detection is unsupervised and only signals unusual patterns. Forecast lags are recalculated with prior forecasts in recursive steps. Metrics are read from actual training output, never invented.

## Technical questions and answers

1. **What problem does JalAI address?** It demonstrates analysis of water pressure, flow and demand signals to help prioritize human review.
2. **Is it connected to physical sensors?** No. The included readings are synthetic and clearly tagged.
3. **Why Java and Python together?** Spring Boot provides a familiar maintainable application backend; Python offers direct access to the scikit-learn ML stack.
4. **Why Spring Boot?** It provides REST, validation, dependency injection and JPA integration with modest setup.
5. **Why FastAPI?** It provides typed request validation and generated OpenAPI documentation for Python inference.
6. **Why MySQL?** Zones, pipelines, readings, predictions and alerts have clear relational links and constraints.
7. **How do the services communicate?** Spring sends JSON over HTTP to the FastAPI service; an unavailable service results in HTTP 503.
8. **What is the source dataset?** A reproducible generator with seed 2027, not a public or municipal dataset.
9. **How large is the sensor dataset?** The default generator creates 20,000 rows.
10. **How many simulated zones and pipelines?** Five zones and twenty pipeline identifiers.
11. **What units are used?** Pressure in bar, flows in L/min, consumption/demand in liters, temperature in Celsius, age in years.
12. **How is a leakage label created?** A noisy probabilistic latent scenario uses multiple conditions; it is not a direct threshold copy of one feature.
13. **How are missing measurements handled?** Median imputation inside a fitted scikit-learn pipeline.
14. **What does the feature engineering compute?** Flow difference, percentage imbalance, pressure deviation and time components.
15. **What is flow imbalance?** Inlet minus outlet, divided by inlet and expressed as a percentage.
16. **Why scale features?** StandardScaler helps the Logistic Regression fit and is part of the consistent pipeline.
17. **Why a pipeline?** It binds preprocessing and estimator so training/inference use the same transformations.
18. **How do you avoid preprocessing leakage?** Imputation and scaling are fit within the training partition only.
19. **How is the classification split made?** Rows are ordered by time and the first 80% is training, later 20% is holdout.
20. **Why chronological split?** It better approximates predicting later readings from earlier history.
21. **How does Logistic Regression work?** It estimates class probability from a weighted linear combination transformed by a logistic function.
22. **How does a Decision Tree work?** It recursively splits feature ranges to reduce impurity; depth and leaf size constrain complexity.
23. **How does Random Forest work?** It averages many randomized trees to reduce variance compared with one tree.
24. **Which model is final?** Whichever candidate achieves best measured holdout F1, then recall and ROC-AUC tie-breakers; read the local metrics file.
25. **Why prioritize F1 and recall?** Missing a simulated leak can be costly in a screening workflow, while F1 makes false alarms visible too.
26. **What is the probability threshold?** 0.40 in the current classifier prediction code; it is a configurable prototype choice in code.
27. **Does probability equal risk category?** No. The classifier probability and weighted rule-based 0–100 score are separate.
28. **What are the risk bands?** LOW below 35, MEDIUM 35–59.99, HIGH 60–79.99, CRITICAL 80 and above.
29. **What is Isolation Forest?** An unsupervised method that isolates observations with random feature splits; unusual points need fewer splits.
30. **Does anomaly mean leak?** No. It means a reading looks unusual and should be checked.
31. **Are anomaly labels used for training or evaluation?** No. Isolation Forest fits the features without the generated anomaly label, and the current training script does not report supervised anomaly precision, recall, F1 or accuracy.
32. **What demand models are compared?** Linear Regression and Random Forest Regressor per zone.
33. **What are demand features?** Prior-day demand, prior seven-day rolling mean, weekday, month, temperature and weekend flag.
34. **How is demand validation split?** Chronologically, with the earliest 80% for training and the later 20% for evaluation.
35. **What are MAE, RMSE and R-squared?** Absolute error average, squared-error scale penalizing larger errors, and explained variance relative to a mean baseline.
36. **How are seven days generated?** Recursively; each forecast becomes the next step's lag and part of the rolling seven-day mean.
37. **What can make recursive forecasts drift?** Errors feed into future lag features, so uncertainty can compound across days.
38. **What is Joblib used for?** Saving fitted sklearn pipelines and model bundles for later inference.
39. **When are artifacts loaded?** The current API helper loads the artifacts when handling an inference request; training is a separate command and never runs per request.
40. **What happens when an artifact is missing?** FastAPI returns HTTP 503 with a training instruction.
41. **What happens when FastAPI is down?** Spring returns service unavailable; it does not fabricate a result.
42. **Where are predictions stored?** Spring persists successful leakage classifications linked to sensor readings in MySQL.
43. **How are alerts produced?** On stored classification, a rule score at least 60 creates an OPEN advisory alert.
44. **What alert states are supported?** OPEN, ACKNOWLEDGED and RESOLVED.
45. **Does JalAI control valves?** No. Recommended actions are advisory.
46. **What is the purpose of Pydantic?** It validates types and numeric bounds at the ML service boundary.
47. **What is Spring Data JPA?** An abstraction for mapping entities to relational tables and implementing repository access.
48. **Why is schema update used?** It simplifies the student prototype; production deployments should use versioned migrations.
49. **What is synthetic data's key weakness?** Metrics only describe the generator's distributions and do not prove real-world generalization.
50. **How should a model be improved?** Obtain authorized labeled field data, validate split design, calibrate probabilities, compare metrics and review false alarms with operators.
51. **What does the frontend fetch?** Summary, analytics, readings and alerts from Spring APIs; scenario actions go through the backend and ML API.
52. **What would you add for production?** Auth, audited migrations, real telemetry integration, monitoring, model governance and operator-approved thresholds.
53. **What is target leakage?** Training with information unavailable at prediction time; this design excludes generated labels and uses past-only lag features.
54. **How can class imbalance affect accuracy?** A model can score highly by predicting the majority class; recall, precision, F1 and confusion matrices reveal that.
55. **What is a confusion matrix?** Counts true/false positive and negative predictions to show error types.
56. **What is ROC-AUC?** A threshold-independent ranking measure based on true-positive versus false-positive rates.
57. **What is the model version?** The current local training bundle reports version `1.0.0`.
58. **Can synthetic accuracy be used on a resume?** It can be described only as synthetic held-out evaluation and only after running training and capturing actual metrics.
59. **Why is historical context visible in the manual form?** The required model features include baselines; the prototype labels its assumed example baseline rather than hiding the assumption.
60. **What did the environment prevent in this build?** Running dependencies and tests: this authoring machine lacked runnable Python 3.11 and Maven/JDK 17. Do not claim these tests ran until they do.

## Five-day learning plan

1. **Day 1:** Read architecture and dataset notes; run generator; inspect CSV columns, missingness and labels.
2. **Day 2:** Trace feature engineering and training scripts; explain chronological split, imputation and each classification metric.
3. **Day 3:** Run FastAPI, inspect OpenAPI docs, test normal and abnormal request payloads, and explain HTTP 503 behavior.
4. **Day 4:** Configure MySQL and Java 17; run Spring, follow one reading from REST request through DB and ML client; transition an alert.
5. **Day 5:** Demonstrate dashboard scenarios, review actual metric JSON, explain limitations, then change one threshold/model parameter and retrain.

