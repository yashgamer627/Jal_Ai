"""Reproducible synthetic readings and daily demand. This is not field data."""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 2027
ROOT = Path(__file__).resolve().parents[1]


def generate(output_dir: Path = ROOT / "data", n: int = 20000) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(SEED)
    output_dir.mkdir(parents=True, exist_ok=True)
    zones = [f"Z{i:02d}" for i in range(1, 6)]
    pipes = [f"P{i:02d}" for i in range(1, 21)]
    ts = pd.date_range(end="2026-10-31 23:45", periods=n, freq="15min")
    zone_idx = rng.integers(0, 5, n)
    pipe_idx = rng.integers(0, 20, n)
    age_by_pipe = np.linspace(2, 48, 20)
    age = age_by_pipe[pipe_idx] + rng.normal(0, 1.5, n)
    temp = 22 + 8*np.sin(2*np.pi*ts.dayofyear.to_numpy()/365) + rng.normal(0, 2, n)
    base_flow = 380 + 40*zone_idx + 0.8*age + 35*np.sin(2*np.pi*ts.hour.to_numpy()/24)
    leak = rng.random(n) < (0.065 + np.clip(age, 0, 50)*0.0012)
    anomaly = rng.random(n) < 0.045
    inlet = np.maximum(5, base_flow + rng.normal(0, 25, n) + leak*rng.uniform(15, 90, n))
    pressure = np.clip(4.2 - .007*age + rng.normal(0, .28, n) - leak*rng.uniform(.05, .65, n), .5, 8)
    pressure += anomaly*rng.choice([-1, 1], n)*rng.uniform(.5, 1.8, n)
    outlet = np.maximum(2, inlet - rng.normal(10, 9, n) - leak*rng.uniform(22, 85, n))
    # Label is a noisy latent operational event, not a direct feature threshold.
    logits = -4.8 + 2.2*leak + .025*age + .7*(inlet-outlet > 35) + .4*(pressure < 3.2) + rng.normal(0, .9, n)
    label = (rng.random(n) < 1/(1+np.exp(-logits))).astype(int)
    consumption = np.maximum(0, outlet*15 + rng.normal(0, 250, n))
    df = pd.DataFrame({"timestamp":ts, "zone_id":np.array(zones)[zone_idx], "pipeline_id":np.array(pipes)[pipe_idx],
        "pressure_bar":pressure, "inlet_flow_lpm":inlet, "outlet_flow_lpm":outlet,
        "consumption_liters":consumption, "temperature_celsius":temp, "pipeline_age_years":age,
        "historical_pressure_bar":np.clip(4.2-.007*age+rng.normal(0,.15,n),.5,8),
        "historical_flow_lpm":np.maximum(5,base_flow+rng.normal(0,15,n)), "leakage_label":label,
        "anomaly_label":anomaly.astype(int)})
    for col in ["pressure_bar", "temperature_celsius", "historical_flow_lpm"]:
        df.loc[rng.choice(n, max(1,n//500), replace=False), col] = np.nan
    df.to_csv(output_dir/"sensor_readings.csv", index=False)
    days = pd.date_range("2025-01-01", "2026-10-31", freq="D")
    demand = []
    for zi, zone in enumerate(zones):
        seasonal = 100000 + zi*12000 + 12000*np.sin(2*np.pi*days.dayofyear.to_numpy()/365)
        weekend = np.where(days.dayofweek.to_numpy() >= 5, -3500, 0)
        vals = np.maximum(1000, seasonal + weekend + rng.normal(0, 4500, len(days)))
        demand.extend(zip(days, [zone]*len(days), vals, 22+8*np.sin(2*np.pi*days.dayofyear.to_numpy()/365)+rng.normal(0,2,len(days))))
    daily = pd.DataFrame(demand, columns=["date","zone_id","demand_liters","temperature_celsius"])
    daily.to_csv(output_dir/"daily_demand.csv", index=False)
    return df, daily


if __name__ == "__main__":
    readings, demand = generate()
    print(f"Wrote {len(readings):,} readings ({readings.leakage_label.mean():.1%} positive) and {len(demand):,} daily demand rows")
