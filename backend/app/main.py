from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import pandas as pd

app = FastAPI(title="CityRide Insights API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
AGG_BASE = PROJECT_ROOT / "data" / "parquet" / "aggregates"

def _read_parquet_safe(subpath: str):
    p = AGG_BASE / subpath
    if not p.exists():
        raise HTTPException(status_code=404, detail=f"Aggregate path not found: {p}")
    df = pd.read_parquet(p)
    return df

@app.get("/api/hourly")
def hourly():
    df = _read_parquet_safe("hourly")
    return df.sort_values("hour_of_day").to_dict(orient="records")

@app.get("/api/zones")
def zones():
    df = _read_parquet_safe("zones")
    return df.sort_values("num_rides", ascending=False).to_dict(orient="records")

@app.get("/api/fare_distance")
def fare_distance():
    df = _read_parquet_safe("fare_distance")
    return df.sort_values("dist_bucket").to_dict(orient="records")

@app.get("/api/payment")
def payment():
    df = _read_parquet_safe("payment")
    return df.to_dict(orient="records")

@app.get("/api/surge")
def surge():
    df = _read_parquet_safe("surge")
    return df.to_dict(orient="records")

@app.get("/health")
def health():
    return {"status": "ok"}
