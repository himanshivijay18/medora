
from fastapi import FastAPI, Query

from backend.services.distance_calculation import search_nearby_doctors


app = FastAPI(
    title="Medora API",
    description="Healthcare assistant API for finding nearby doctors and hospitals.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Medora API!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/doctors/nearby")
def nearby_doctors(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(10, gt=0, le=500),
    specialty: str = Query("all", min_length=1)
):

    result = search_nearby_doctors(
        user_latitude=latitude,
        user_longitude=longitude,
        radius_km=radius_km,
        specialty=specialty
    )

    return result
