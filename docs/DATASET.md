# JalAI synthetic datasets

## What the project has

JalAI does not use municipal records or physical sensor feeds. The Python generator at [`ml-service/training/generate_dataset.py`](../ml-service/training/generate_dataset.py) creates synthetic data with NumPy seed `2027`, so each run is reproducible.

| Dataset | Size and period | Main use |
|---|---|---|
| Sensor readings | 20,000 rows, sampled every 15 minutes, ending 2026-10-31 23:45; roughly Apr–Oct 2026 | Leakage-classifier training/evaluation and Isolation Forest fitting |
| Daily demand | 3,345 rows: daily values for each of 5 zones from 2025-01-01 through 2026-10-31 | Per-zone model comparison and seven-day forecasts |

The 20 pipeline IDs are `P01`–`P20`; zones are `Z01`–`Z05`. Zone and pipeline IDs are assigned randomly to readings. Pipeline ages are associated with pipeline IDs by a 2–48 year range, with small random noise. Units are pressure in bar, flow in liters/minute, consumption and demand in liters, temperature in Celsius, and pipeline age in years.

## How sensor readings are simulated

The generator creates a seasonal temperature pattern, a zone/age/time-of-day baseline flow, and random measurement variation. A latent leak flag is sampled with a probability that increases with age. That hidden flag shifts inlet flow upward, lowers pressure, and increases the simulated gap between inlet and outlet flow. A separate anomaly flag is sampled for about 4.5% of rows and adds a positive or negative pressure disturbance.

The training target `leakage_label` is a **noisy probability-based label**, not a single pressure or flow threshold. In simplified form:

```text
logit = -4.8
        + 2.2 * latent_leak
        + 0.025 * pipeline_age_years
        + 0.7 * (inlet_flow - outlet_flow > 35)
        + 0.4 * (pressure < 3.2)
        + Gaussian noise (mean 0, standard deviation 0.9)

probability = sigmoid(logit)
leakage_label = Bernoulli(probability)
```

This creates overlapping classes and label noise for a prototype exercise. It also means the labels reflect the assumptions built into this generator; the model is not learning confirmed real-world leak investigations. Random missing values are inserted into `pressure_bar`, `temperature_celsius`, and `historical_flow_lpm` (about 0.2% in each column).

Sensor columns: `timestamp`, `zone_id`, `pipeline_id`, `pressure_bar`, `inlet_flow_lpm`, `outlet_flow_lpm`, `consumption_liters`, `temperature_celsius`, `pipeline_age_years`, `historical_pressure_bar`, `historical_flow_lpm`, `leakage_label`, and `anomaly_label`.

## Daily demand simulation

For each zone, daily demand combines a seasonal curve, a zone-specific offset, a lower weekend level, and Gaussian noise. Temperature follows a seasonal curve with additional noise. The resulting demand values are synthetic and do not come from meters. Columns are `date`, `zone_id`, `demand_liters`, and `temperature_celsius`.

## Split and model use

The classification script orders rows by timestamp and uses the first 80% for training and the latest 20% for holdout evaluation. With 20,000 generated rows, that is about 16,000 training and 4,000 holdout examples. The imputer and scaler are fitted as part of the scikit-learn pipeline on the training subset only.

Demand data is split chronologically within each zone. The Isolation Forest is fitted to training-period sensor features without using `anomaly_label`. **The current script does not calculate anomaly detection precision, recall, F1, or accuracy against `anomaly_label`.** Do not claim a measured anomaly accuracy from the current report.

The generated CSVs are ignored by Git. The Docker image generates data and trains models during its build; the final runtime image contains the fitted model artifacts and metrics report, not the raw CSV files. Dashboard scenario buttons create separate, small synthetic examples for live inference; they do not retrain the model or alter the holdout evaluation.

## What results mean

Metrics describe how models behave on data from this generator's later time window. They do not estimate performance on a real utility network. The simulator does not represent hydraulic topology, sensor calibration, operational policy, field-confirmed leak labels, or the full range of physical failure modes. A real deployment would need authorized, labeled field data, evaluation with operators, and calibration before operational use.

