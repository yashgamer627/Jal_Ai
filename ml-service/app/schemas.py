from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class ReadingInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pipeline_id: str = Field(min_length=1, max_length=40)
    zone_id: str = Field(min_length=1, max_length=40)
    pressure_bar: float = Field(gt=0, le=20)
    inlet_flow_lpm: float = Field(ge=0, le=10000)
    outlet_flow_lpm: float = Field(ge=0, le=10000)
    consumption_liters: float = Field(ge=0, le=1000000)
    temperature_celsius: float = Field(ge=-20, le=70)
    pipeline_age_years: float = Field(ge=0, le=200)
    historical_pressure_bar: float = Field(gt=0, le=20)
    historical_flow_lpm: float = Field(ge=0, le=10000)
    timestamp: datetime | None = None


class DemandInput(BaseModel):
    zone_id: str = Field(min_length=1, max_length=40)
    history_liters: list[float] | None = Field(default=None, min_length=14, max_length=365)
    temperature_celsius: float = Field(default=24, ge=-20, le=70)
    days: int = Field(default=7, ge=1, le=7)


class AlertStatus(BaseModel):
    status: str
