import json
import logging
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from fastapi import FastAPI, HTTPException
from .schemas import ReadingInput, DemandInput
from .predictor import load_artifact, leak_prediction, anomaly_prediction, forecast, ROOT

logging.basicConfig(level=logging.INFO)
logger=logging.getLogger("jalai.ml")
@lru_cache(maxsize=3)
def artifact(name: str): return load_artifact(name)

@asynccontextmanager
async def lifespan(application):
    for name in ["leakage","anomaly","demand"]:
        try: artifact(name)
        except FileNotFoundError as exc: logger.warning("%s",exc)
    yield

app=FastAPI(title="JalAI ML Service",version="1.0.0",description="Academic decision-support prototype using reproducible synthetic data.",lifespan=lifespan)
@app.get("/health")
def health(): return {"status":"ok","service":"jalai-ml","models_ready":all((ROOT/"models"/f"{m}.joblib").exists() for m in ["leakage","anomaly","demand"])}
@app.post("/predict/leakage")
def predict_leakage(payload: ReadingInput):
    try: return leak_prediction(payload.model_dump(),artifact("leakage"))
    except FileNotFoundError as exc: raise HTTPException(503,str(exc))
    except Exception as exc: logger.exception("Leakage inference failed"); raise HTTPException(500,"Leakage inference failed") from exc
@app.post("/predict/anomaly")
def predict_anomaly(payload: ReadingInput):
    try: return anomaly_prediction(payload.model_dump(),artifact("anomaly"))
    except FileNotFoundError as exc: raise HTTPException(503,str(exc))
    except Exception as exc: logger.exception("Anomaly inference failed"); raise HTTPException(500,"Anomaly inference failed") from exc
@app.post("/predict/demand")
def predict_demand(payload: DemandInput):
    try:
        bundles=artifact("demand")
        history=payload.history_liters or bundles.get(payload.zone_id,{}).get("history")
        if not history: raise KeyError(f"No trained demand history for zone {payload.zone_id}")
        return {"zone_id":payload.zone_id,"history_source":"training dataset recent observed demand" if payload.history_liters is None else "user supplied history","forecasts":forecast(payload.zone_id,history,payload.temperature_celsius,payload.days,bundles)}
    except FileNotFoundError as exc: raise HTTPException(503,str(exc))
    except KeyError as exc: raise HTTPException(404,str(exc))
    except Exception as exc: logger.exception("Forecast failed"); raise HTTPException(500,"Forecast failed") from exc
@app.get("/models/metrics")
def model_metrics():
    path=ROOT/"reports/metrics.json"
    if not path.exists(): raise HTTPException(503,"Training metrics unavailable; train models first.")
    return json.loads(path.read_text(encoding="utf-8"))
@app.get("/models/info")
def model_info():
    return {"version":"1.0.0","artifacts":{m:(ROOT/"models"/f"{m}.joblib").exists() for m in ["leakage","anomaly","demand"]},"data":"Synthetic academic demonstration data"}
