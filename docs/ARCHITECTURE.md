# JalAI architecture

```mermaid
flowchart LR
  Browser[Responsive dashboard] -->|/api JSON| Spring[Spring Boot 3 / Java 17]
  Spring --> MySQL[(MySQL 8)]
  Spring -->|HTTP JSON| FastAPI[FastAPI / Python]
  FastAPI --> Models[Joblib pipelines]
  Trainer[Dataset generator and training scripts] --> CSV[(Synthetic CSV)]
  CSV --> Trainer
  Trainer --> Models
```

Spring serves the static dashboard, stores readings, successful leakage predictions and alerts, and proxies prediction requests. Local development uses MySQL; the public free Render demo activates an in-memory H2 profile, so demo records reset when Render sleeps or restarts. The Python service loads pre-trained artifacts at request time in this first implementation (the API process is not intended to retrain); train artifacts before startup. Isolation Forest flags unusual observations but is not proof of a leak. Risk score is an application rule combining estimated probability, flow imbalance, pressure deviation and age. High score can create an advisory alert. There is no valve or infrastructure control.

The classifier uses a chronological 80/20 holdout. Forecast models are fit and evaluated chronologically per zone; next-day lag and seven-day mean update recursively for seven steps. Manual prediction uses an explicitly visible demonstration historical baseline (4.1 bar, 400 L/min); replace it with a stored history window for a field system.

