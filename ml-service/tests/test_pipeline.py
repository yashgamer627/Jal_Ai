from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from training.generate_dataset import generate
from app.predictor import row_features
from app.main import app
from fastapi.testclient import TestClient

def test_generator_is_reproducible_shape(tmp_path):
    readings,demand=generate(tmp_path,n=2000)
    assert len(readings)==2000 and readings.zone_id.nunique()==5 and readings.pipeline_id.nunique()==20
    assert {0,1}.issuperset(set(readings.leakage_label.unique())) and len(demand)>0

def test_feature_engineering():
    row={"timestamp":None,"pressure_bar":4,"inlet_flow_lpm":100,"outlet_flow_lpm":80,"consumption_liters":1000,
         "pipeline_age_years":10,"temperature_celsius":22,"historical_pressure_bar":4.2,"historical_flow_lpm":90}
    features=row_features(row)
    assert features.flow_difference.iloc[0]==20 and round(features.flow_imbalance_pct.iloc[0])==20

def test_invalid_inputs_are_rejected():
    client=TestClient(app)
    response=client.post('/predict/leakage',json={"pipeline_id":"P01","zone_id":"Z01","pressure_bar":-1})
    assert response.status_code==422

def test_missing_artifact_returns_service_unavailable(monkeypatch):
    import app.main as service
    monkeypatch.setattr(service,"artifact",lambda name: (_ for _ in ()).throw(FileNotFoundError("artifact missing")))
    client=TestClient(app)
    response=client.post('/predict/leakage',json={"pipeline_id":"P01","zone_id":"Z01","pressure_bar":4,"inlet_flow_lpm":100,"outlet_flow_lpm":90,"consumption_liters":1000,"temperature_celsius":22,"pipeline_age_years":10,"historical_pressure_bar":4,"historical_flow_lpm":100})
    assert response.status_code==503

