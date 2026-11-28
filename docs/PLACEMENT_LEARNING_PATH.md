# JalAI placement learning path

Use this as a guided course, not a memorization sheet. For each session, read the linked source, explain the idea out loud in your own words, then compare your explanation with the interview notes. The goal is to explain design choices and limits honestly.

## Session 1 — Project story and scope

**Learn:** What problem the prototype explores, what it does end-to-end, and what it does not do.

**Study:** [Architecture](ARCHITECTURE.md), [README](../README.md), and [Interview guide](INTERVIEW_GUIDE.md).

**Practice:** Give a 30-second introduction. Say clearly that this is a synthetic academic decision-support prototype; it has no connected sensors and does not control valves.

## Session 2 — Dataset and label generation

**Learn:** Dataset sizes, fields, units, seed, simulated signals, target-label rule, missingness, and split.

**Study:** [Dataset notes](DATASET.md) and [`generate_dataset.py`](../ml-service/training/generate_dataset.py).

**Practice:** Explain why generated labels are a demonstration target, not field truth. Explain why a chronological holdout is used.

## Session 3 — Features and preprocessing

**Learn:** Raw vs derived features, median imputation, scaling, and how the fitted pipeline keeps training and inference transformations consistent.

**Study:** [`train_all.py`](../ml-service/training/train_all.py) and [`predictor.py`](../ml-service/app/predictor.py).

**Practice:** Explain flow difference, flow imbalance percentage, and pressure deviation. Explain why imputation/scaling are fitted on training data only.

## Session 4 — Classification models

**Learn:** Logistic Regression, a constrained Decision Tree, Random Forest, class weighting, and the probability threshold of 0.40.

**Study:** [`train_all.py`](../ml-service/training/train_all.py) and [ML explanation](ML_EXPLANATION.md).

**Practice:** Explain why the selected model is chosen by F1, then recall and ROC-AUC, rather than accuracy alone.

## Session 5 — Metrics, imbalance, and honest claims

**Learn:** Confusion matrix, accuracy, precision, recall, F1, ROC-AUC, class imbalance, and the gap between synthetic evaluation and field validation.

**Study:** The current [metrics JSON](https://jalai.onrender.com/api/models/metrics) and [interview guide](INTERVIEW_GUIDE.md).

**Practice:** Explain why 91.6% Random Forest accuracy is not the headline. In the current 4,000-row holdout, there are 178 positives and 3,822 negatives. Predicting every row as negative would score 95.55% accuracy while detecting zero positives. The Random Forest's confusion matrix is TN=3,575, FP=247, FN=89, TP=89: it catches 50% of the positive examples, with 26.5% precision and 34.6% F1. State that these are synthetic holdout results only.

## Session 6 — Anomalies and demand forecasting

**Learn:** Why Isolation Forest is unsupervised, why an anomaly is not proof of a leak, and how per-zone demand models are compared and forecast recursively.

**Study:** [`train_all.py`](../ml-service/training/train_all.py), [`predictor.py`](../ml-service/app/predictor.py), and [ML explanation](ML_EXPLANATION.md).

**Important accuracy note:** The generator creates `anomaly_label`, but the current training code fits Isolation Forest without it and does not report anomaly precision/recall/accuracy. Say this plainly if asked. Demand uses MAE, RMSE, and R², not classification accuracy.

## Session 7 — One dashboard action through the system

**Learn:** How a scenario request travels from the browser to Spring, then FastAPI, then persistence and dashboard refresh.

**Study:** [`app.js`](../backend/src/main/resources/static/js/app.js), [`ApiController.java`](../backend/src/main/java/com/jalai/controller/ApiController.java), and [`main.py`](../ml-service/app/main.py).

**Practice:** Trace the **Potential leak** button: it sends a predefined simulated reading to the Java API; Spring stores the reading and calls Python for leakage/anomaly output; Spring stores the successful prediction and may open an advisory alert; the browser refreshes its dashboard data. No model retraining occurs when you click a scenario.

## Session 8 — Persistence and deployment

**Learn:** Local MySQL vs hosted H2, Docker build stages, model artifacts, environment configuration, and the free-host reset behavior.

**Study:** [Free hosting notes](FREE_HOSTING.md), [`Dockerfile`](../Dockerfile), and `backend/src/main/resources/application-hosted.properties`.

**Practice:** Explain that local development uses MySQL, while the public free demo uses in-memory H2. Render can sleep/restart, which resets hosted demo readings and alerts. The models and metrics are baked into the image; the generated CSVs are not committed to Git.

## Session 9 — Limitations and next steps

**Learn:** How to discuss synthetic labels, simulator bias, false positives, data shift, no authentication, temporary storage, and missing anomaly validation without overselling.

**Practice:** Propose a responsible next step: obtain permissioned, labeled operating data; define a time/pipeline-aware evaluation; review errors with domain operators; then calibrate thresholds before any real-world use.

## Session 10 — Mock interview

Answer questions without reading notes. Include one design reason, one limitation, and evidence from the current code or metrics when appropriate. Start with the questions in [Interview guide](INTERVIEW_GUIDE.md), then practice the project pitch, dataset explanation, request-flow explanation, and model-metric defense.

## Dataset answer to rehearse

> “We did not have access to real sensor data, so I wrote a NumPy/Pandas generator with seed 2027. It creates 20,000 noisy 15-minute sensor readings for five zones and twenty pipeline IDs, plus daily synthetic demand for each zone. A latent leak signal influences flow and pressure, and a noisy probabilistic rule creates the classification target. We evaluate classifiers on the latest 20% of timestamps after training on the first 80%. These results only measure behavior on our simulator; they are not field-accuracy claims.”

