# JalAI — Water Distribution Monitoring Prototype

JalAI is a locally runnable academic decision-support application for exploring simulated municipal water network readings. It combines a Java 17 / Spring Boot backend, Python / scikit-learn model service, MySQL persistence, and a responsive JavaScript dashboard. It is not certified infrastructure software; data is synthetic and no physical sensor or valve is connected.

## Features

- Reproducible 20,000-reading synthetic data generator across five zones and twenty pipelines.
- Leakage classifier comparison: Logistic Regression, Decision Tree, Random Forest; time-ordered holdout and F1/recall-first final selection.
- Isolation Forest anomaly detection with advisory inspection guidance.
- Per-zone daily Linear Regression / Random Forest demand evaluation and recursive seven-day forecasts.
- FastAPI prediction, forecast, health, metrics and model information endpoints.
- Spring APIs, MySQL entities, recorded readings/predictions, rule-based risk and alert state changes.
- Dashboard cards, recent pressure and risk charts, pipeline data, scenario buttons, manual prediction, alerts and model metrics.

## Architecture and workflow

See [architecture](docs/ARCHITECTURE.md), [dataset assumptions](docs/DATASET.md), [ML details](docs/ML_EXPLANATION.md) and [API reference](docs/API_DOCUMENTATION.md). The synthetic generator uses seed 2027. Training writes `ml-service/reports/metrics.json` during local setup or the hosted Docker image build. Quote metrics only from a real run, and identify them as synthetic holdout results.

For a structured placement-interview course, see the [JalAI learning path](docs/PLACEMENT_LEARNING_PATH.md) and [interview guide](docs/INTERVIEW_GUIDE.md).

## Free online deployment

For a free Render Docker service, follow [the hosting setup](docs/FREE_HOSTING.md). The first image build trains the synthetic models. The hosted demo uses temporary in-memory storage and resets when the service sleeps or restarts.

## Requirements

Windows 10/11, Python 3.11, JDK 17, Maven 3.8+, and MySQL 8. Chart.js and the optional font are fetched from CDNs by the dashboard. Environment variables can configure DB connection: `DB_URL`, `DB_USER`, `DB_PASSWORD`, `ML_SERVICE_URL`. Defaults use a local database user `jalai` and password `change-me`; configure a local account and never commit credentials. `.env.example` documents names but Spring does not automatically load `.env`.

## Setup (PowerShell)

From the repository root:

```powershell
py -3.11 -m venv ml-service/.venv
& ml-service/.venv/Scripts/python.exe -m pip install -r ml-service/requirements.txt
& ml-service/.venv/Scripts/python.exe ml-service/training/generate_dataset.py
Push-Location ml-service/training
& ../.venv/Scripts/python.exe train_all.py
Pop-Location
```

Or run `scripts/setup.ps1` to do those steps together. Create/configure MySQL:

```powershell
mysql -u root -p -e "SOURCE database/schema.sql"
mysql -u root -p jalai_db -e "SOURCE database/seed.sql"
$env:DB_URL='jdbc:mysql://localhost:3306/jalai_db?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC'
$env:DB_USER='jalai'
$env:DB_PASSWORD='your-local-password'
```

Start ML service in one terminal:

```powershell
Set-Location ml-service
& ./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Start Spring in another terminal:

```powershell
Set-Location backend
mvn spring-boot:run
```

Open dashboard at [http://localhost:8080](http://localhost:8080), Java OpenAPI at [http://localhost:8080/swagger-ui/index.html](http://localhost:8080/swagger-ui/index.html), and ML docs at [http://localhost:8000/docs](http://localhost:8000/docs). Java seeds five zones and twenty pipelines on first start. Simulation readings are tagged simulated. The browser dashboard's scenario controls call the Java scenario endpoint; the manual form sends actual entered values to the ML classifier and declares the demonstration historical baseline.

## Tests and evaluation

ML tests: `Set-Location ml-service; ./.venv/Scripts/python.exe -m pytest`. Java tests/build: `Set-Location backend; mvn test`. These commands have not been executed in the authoring environment because Python 3.11 and Maven/JDK 17 were unavailable (the environment had no runnable Python and Java 8). Run both after installing dependencies. Training creates measured metrics; do not quote synthetic test metrics as production accuracy. Test status and environment blockers are tracked in [BUILD_STATUS.md](BUILD_STATUS.md).

## Troubleshooting

- Python launcher not found: install Python 3.11 and enable the Windows `py` launcher.
- Missing model artifact / HTTP 503: generate data, run `train_all.py` from `ml-service/training`, then restart FastAPI.
- Java version mismatch: install a JDK 17 and update `JAVA_HOME` and `PATH`.
- MySQL authentication: ensure `jalai_db` exists and set `DB_URL`, `DB_USER`, `DB_PASSWORD` in the same PowerShell session as Maven.
- Port in use: change `server.port` or Uvicorn's `--port`.
- ML connection error: confirm `/health` at port 8000 and set `ML_SERVICE_URL` if needed.
- Maven build/dependency errors: check Java 17 and network access to Maven Central.

## Limitations and next steps

Synthetic distributions cannot establish field generalization. The demonstration manual form uses a stated historical baseline; production inputs need actual per-pipeline history. Model artifacts are local files and Java's `ddl-auto=update` is for a student prototype, not migration management. Further work should validate on documented operational data, calibrate thresholds with utility operators, add authenticated roles, add historical demand overlays, strengthen integration tests, and package a Maven Wrapper.

## GitHub description

**JalAI is an open-source academic water network monitoring prototype combining Spring Boot, MySQL, scikit-learn, FastAPI and an interactive dashboard for synthetic leak risk classification, anomaly detection and seven-day demand forecasting.**

## Resume bullets (accurate to this code)

- Built a Java 17 Spring Boot REST backend with MySQL persistence for simulated water readings, model predictions and advisory alerts.
- Developed a reproducible synthetic sensor dataset and compared Logistic Regression, Decision Tree and Random Forest pipelines using a chronological holdout.
- Implemented FastAPI endpoints for supervised leak risk, Isolation Forest anomaly scoring and recursive per-zone demand forecasts.
- Created a responsive JavaScript dashboard that consumes backend APIs for monitoring, model-driven scenario simulation and alert review.

