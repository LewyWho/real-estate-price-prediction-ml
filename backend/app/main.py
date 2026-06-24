# © 2026 Вахнин А. Н.
# Система прогнозирования цен на недвижимость
# Разработано в рамках выпускной квалификационной работы

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.errors import DataSourceError, register_error_handlers
from app.prediction import PredictionService
from app.schemas import PredictionRequest, PredictionResponse


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("real_estate_analytics_api")

app = FastAPI(title=settings.api_title)
register_error_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

prediction_service: PredictionService | None = None
startup_error: str | None = None

try:
    prediction_service = PredictionService()
except DataSourceError as exc:
    startup_error = str(exc)
    logger.error("Prediction service initialization failed: %s", exc)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "real-estate-analytics-api",
    }


@app.get("/api/meta")
def meta():
    return {
        "region": "Нижегородская область",
        "model_type": "ExtraTreesRegressor",
        "available_modules": [
            "price_prediction",
            "infrastructure_analysis",
            "price_fairness",
            "location_analytics",
            "analogs_prepared",
        ],
        "roles_planned": ["admin", "agency_analyst", "developer", "user"],
    }


@app.post("/api/predict", response_model=PredictionResponse)
def predict(data: PredictionRequest):
    if prediction_service is None:
        logger.error("Prediction service unavailable: %s", startup_error)
        raise HTTPException(
            status_code=503,
            detail="Сервис прогнозирования временно недоступен. Проверьте подготовку модели и данных инфраструктуры.",
        )

    return prediction_service.predict(data)
