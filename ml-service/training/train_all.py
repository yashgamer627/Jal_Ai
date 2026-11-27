"""Train, compare and serialize classification, anomaly and demand models."""
import json
from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import IsolationForest, RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,
    confusion_matrix, mean_absolute_error, mean_squared_error, r2_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from generate_dataset import generate, ROOT

MODEL_DIR, REPORT_DIR = ROOT/"models", ROOT/"reports"
BASE = ["pressure_bar","inlet_flow_lpm","outlet_flow_lpm","flow_difference","flow_imbalance_pct",
        "pressure_deviation","consumption_liters","pipeline_age_years","temperature_celsius",
        "historical_pressure_bar","historical_flow_lpm","hour","day_of_week"]


def features(df: pd.DataFrame) -> pd.DataFrame:
    x=df.copy()
    x["flow_difference"] = x.inlet_flow_lpm-x.outlet_flow_lpm
    x["flow_imbalance_pct"] = 100*x.flow_difference/x.inlet_flow_lpm.clip(lower=1)
    x["pressure_deviation"] = x.pressure_bar-x.historical_pressure_bar
    times=pd.to_datetime(x.timestamp)
    x["hour"],x["day_of_week"] = times.dt.hour,times.dt.dayofweek
    return x[BASE]


def train() -> dict:
    if not (ROOT/"data/sensor_readings.csv").exists(): generate()
    df=pd.read_csv(ROOT/"data/sensor_readings.csv").drop_duplicates().dropna(subset=["leakage_label"])
    df["timestamp"]=pd.to_datetime(df.timestamp)
    # Temporal holdout keeps later observations out of training.
    cut=df.timestamp.quantile(.8); train_df=df[df.timestamp<=cut]; test_df=df[df.timestamp>cut]
    Xtr,Xte=features(train_df),features(test_df); ytr,yte=train_df.leakage_label.astype(int),test_df.leakage_label.astype(int)
    prep=Pipeline([("imputer",SimpleImputer(strategy="median")),("scale",StandardScaler())])
    candidates={"LogisticRegression":LogisticRegression(class_weight="balanced",max_iter=1000),
        "DecisionTree":DecisionTreeClassifier(max_depth=8,min_samples_leaf=20,class_weight="balanced",random_state=2027),
        "RandomForest":RandomForestClassifier(n_estimators=160,max_depth=12,min_samples_leaf=8,class_weight="balanced_subsample",random_state=2027,n_jobs=-1)}
    results={}; fitted={}
    for name,model in candidates.items():
        pipe=Pipeline([("preprocess",prep),("model",model)]).fit(Xtr,ytr)
        prob=pipe.predict_proba(Xte)[:,1]; pred=(prob>=.4).astype(int)
        results[name]={"accuracy":float(accuracy_score(yte,pred)),"precision":float(precision_score(yte,pred,zero_division=0)),
            "recall":float(recall_score(yte,pred,zero_division=0)),"f1":float(f1_score(yte,pred,zero_division=0)),
            "roc_auc":float(roc_auc_score(yte,prob)),"confusion_matrix":confusion_matrix(yte,pred).tolist()}
        fitted[name]=pipe
    chosen=max(results,key=lambda k:(results[k]["f1"],results[k]["recall"],results[k]["roc_auc"]))
    # Isolation Forest trains only on the training partition and never consumes anomaly labels.
    anomaly=Pipeline([("preprocess",Pipeline([("imputer",SimpleImputer(strategy="median")),("scale",StandardScaler())])),
                      ("model",IsolationForest(contamination=.05,random_state=2027,n_estimators=150))]).fit(Xtr)
    daily=pd.read_csv(ROOT/"data/daily_demand.csv",parse_dates=["date"])
    forecast_results={}; forecast_models={}
    for zone,group in daily.groupby("zone_id"):
        g=group.sort_values("date").copy(); g["lag1"]=g.demand_liters.shift(1); g["lag7"]=g.demand_liters.shift(1).rolling(7).mean()
        g["dow"]=g.date.dt.dayofweek; g["month"]=g.date.dt.month; g["weekend"]=(g.dow>=5).astype(int)
        g=g.dropna(); split=int(len(g)*.8); tr,te=g.iloc[:split],g.iloc[split:]
        cols=["lag1","lag7","dow","month","temperature_celsius","weekend"]
        local={"LinearRegression":LinearRegression(),"RandomForestRegressor":RandomForestRegressor(n_estimators=120,min_samples_leaf=4,random_state=2027)}
        scores={}
        for name,m in local.items():
            m.fit(tr[cols],tr.demand_liters); p=m.predict(te[cols])
            scores[name]={"mae":float(mean_absolute_error(te.demand_liters,p)),"rmse":float(np.sqrt(mean_squared_error(te.demand_liters,p))),"r2":float(r2_score(te.demand_liters,p))}
        best=max(scores,key=lambda k:scores[k]["r2"])
        full=local[best].fit(g[cols],g.demand_liters); forecast_models[zone]={"model":full,"features":cols,"last_date":str(g.date.max().date()),"history":g.demand_liters.tail(14).tolist(),"temperature":float(g.temperature_celsius.tail(30).mean())}
        forecast_results[zone]={"selected":best,"metrics":scores}
    MODEL_DIR.mkdir(parents=True,exist_ok=True); REPORT_DIR.mkdir(parents=True,exist_ok=True)
    joblib.dump({"model":fitted[chosen],"features":BASE,"version":"1.0.0","selected_model":chosen},MODEL_DIR/"leakage.joblib")
    joblib.dump({"model":anomaly,"features":BASE,"version":"1.0.0"},MODEL_DIR/"anomaly.joblib")
    joblib.dump(forecast_models,MODEL_DIR/"demand.joblib")
    metrics={"trained_at":datetime.now(timezone.utc).isoformat(),"version":"1.0.0","classification":{"selected":chosen,"candidates":results},"forecasting":forecast_results,"anomaly":{"contamination":.05,"note":"Unsupervised fit; labels reserved for evaluation."},"data":{"rows":len(df),"positive_rate":float(df.leakage_label.mean()),"temporal_split":"first 80% / final 20%"}}
    (REPORT_DIR/"metrics.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    return metrics


if __name__=="__main__": print(json.dumps(train(),indent=2))
