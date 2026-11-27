# API quick reference

Spring: `http://localhost:8080`; OpenAPI UI: `/swagger-ui/index.html`. ML: `http://localhost:8000`; interactive docs: `/docs`.

| Method and path | Purpose |
|---|---|
| GET `/api/zones`, `/api/pipelines`, `/api/readings`, `/api/predictions`, `/api/alerts`, `/api/alerts/active` | List seeded or recorded data |
| POST `/api/readings` | Persist a validated sensor reading |
| POST `/api/readings/{id}/predict` | Run classifier, persist prediction, create alert at risk score ≥60 |
| POST `/api/predictions/leakage`, `/api/predictions/anomaly` | Proxy to ML service |
| GET `/api/models/metrics` | Training metrics from ML service |
| POST `/api/forecasts/generate` | Proxy to daily forecast endpoint |
| PATCH `/api/alerts/{id}/status` | `{"status":"ACKNOWLEDGED"}` or `RESOLVED` |
| GET `/api/dashboard/summary`, `/api/dashboard/analytics` | Dashboard values |
| POST `/api/simulation/scenario` | Submit `{ "scenario":"leakage", "pipelineId":"1" }` through reading, prediction and alert flow |
| GET `/health`, POST `/predict/leakage`, `/predict/anomaly`, `/predict/demand`, GET `/models/metrics`, `/models/info` | Direct ML endpoints |

Example reading uses `pipelineId` (database numeric ID), `pressureBar`, `inletFlowLpm`, `outletFlowLpm`, `consumptionLiters`, `temperatureCelsius`, `historicalPressureBar`, `historicalFlowLpm`; simulated defaults true. FastAPI uses snake_case fields. Values are validated and missing model artifacts return HTTP 503. Java reports unavailable ML service as HTTP 503 rather than fabricating an answer.
