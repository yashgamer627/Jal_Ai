from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]


def row_features(data: dict) -> pd.DataFrame:
    at=data.get("timestamp") or datetime.now(timezone.utc)
    return pd.DataFrame([{
        "pressure_bar":data["pressure_bar"],"inlet_flow_lpm":data["inlet_flow_lpm"],"outlet_flow_lpm":data["outlet_flow_lpm"],
        "flow_difference":data["inlet_flow_lpm"]-data["outlet_flow_lpm"],
        "flow_imbalance_pct":100*(data["inlet_flow_lpm"]-data["outlet_flow_lpm"])/max(data["inlet_flow_lpm"],1),
        "pressure_deviation":data["pressure_bar"]-data["historical_pressure_bar"],
        "consumption_liters":data["consumption_liters"],"pipeline_age_years":data["pipeline_age_years"],
        "temperature_celsius":data["temperature_celsius"],"historical_pressure_bar":data["historical_pressure_bar"],
        "historical_flow_lpm":data["historical_flow_lpm"],"hour":at.hour,"day_of_week":at.weekday()}])


def load_artifact(name: str):
    path=ROOT/"models"/f"{name}.joblib"
    if not path.exists(): raise FileNotFoundError(f"Model artifact missing: {path.name}. Run training/train_all.py first.")
    return joblib.load(path)


def leak_prediction(data: dict, bundle: dict) -> dict:
    x=row_features(data); model=bundle["model"]
    prob=float(model.predict_proba(x)[0,1]); pred=int(prob>=.4)
    imbalance=float(x.flow_imbalance_pct.iloc[0]); dev=abs(float(x.pressure_deviation.iloc[0]))
    # Separate transparent risk score combines model probability with operating factors.
    score=min(100,prob*65+min(imbalance/50,1)*20+min(dev/1.5,1)*10+min(data["pipeline_age_years"]/50,1)*5)
    risk="CRITICAL" if score>=80 else "HIGH" if score>=60 else "MEDIUM" if score>=35 else "LOW"
    anomalies=[]
    if imbalance>=15: anomalies.append({"reading":"flow_imbalance_pct","value":round(imbalance,2),"unit":"%"})
    if dev>=.5: anomalies.append({"reading":"pressure_deviation","value":round(dev,2),"unit":"bar"})
    return {"pipeline_id":data["pipeline_id"],"zone_id":data["zone_id"],"predicted_class":pred,"leakage_probability":prob,
        "risk_score":round(score,2),"risk_category":risk,"prediction_timestamp":datetime.now(timezone.utc).isoformat(),
        "model_version":bundle["version"],"model_name":bundle["selected_model"],"relevant_abnormal_readings":anomalies}


def anomaly_prediction(data: dict, bundle: dict) -> dict:
    x=row_features(data); model=bundle["model"]; raw=float(model.decision_function(x)[0]); flagged=int(model.predict(x)[0]==-1)
    imbalance=float(x.flow_imbalance_pct.iloc[0]); dev=float(x.pressure_deviation.iloc[0]); actions=[]
    if abs(dev)>.6: actions.append("Inspect pressure sensor and compare against the zone baseline.")
    if imbalance>15: actions.append("Inspect the pipeline and verify inlet/outlet meter readings.")
    if not actions: actions.append("Review the reading against recent operating history.")
    return {"pipeline_id":data["pipeline_id"],"zone_id":data["zone_id"],"is_anomalous":bool(flagged),"anomaly_score":raw,
        "relevant_abnormal_readings":[{"name":"pressure_deviation_bar","value":dev},{"name":"flow_imbalance_pct","value":imbalance}],
        "recommended_action":" ".join(actions),"interpretation":"An anomaly is an unusual pattern, not proof of a leak."}


def forecast(zone_id: str, history: list[float], temperature: float, days: int, bundles: dict) -> list[dict]:
    if zone_id not in bundles: raise KeyError(f"No trained demand model for zone {zone_id}")
    item=bundles[zone_id]; values=list(history); start=pd.Timestamp(item["last_date"])+pd.Timedelta(days=1)
    out=[]
    for i in range(days):
        date=start+pd.Timedelta(days=i); lag1=values[-1]; lag7=float(np.mean(values[-7:])); dow=date.dayofweek
        row=pd.DataFrame([[lag1,lag7,dow,date.month,temperature,int(dow>=5)]],columns=item["features"])
        value=max(0,float(item["model"].predict(row)[0])); out.append({"date":str(date.date()),"demand_liters":round(value,2)}); values.append(value)
    return out
