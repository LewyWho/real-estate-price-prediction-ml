# © 2026 Вахнин А. Н.
# Система прогнозирования цен на недвижимость
# Разработано в рамках выпускной квалификационной работы

import logging
import re
from pathlib import Path

import joblib
import pandas as pd
from pydantic import ValidationError

from app.analogs import AnalogSearchService
from app.errors import DataSourceError, PredictionRuntimeError
from app.explain import (
    build_explanation,
    build_factor_summary,
    build_infrastructure_summary,
    build_location_analytics,
)
from app.geo_features import GeoFeatureBuilder
from app.schemas import PredictionRequest, PredictionResponse


BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "model" / "extra_trees_price_model.joblib"
FEATURES_PATH = BASE_DIR / "model" / "model_input_features.txt"

logger = logging.getLogger("real_estate_analytics_api")


def clean_feature_name(name: str) -> str:
    name = str(name).strip()
    name = re.sub(r"^\d+\.\s*", "", name)
    return name.strip()


def calculate_price_fairness(predicted_price: int, listing_price: float | None) -> dict:
    if listing_price is None:
        return {
            "listing_price_rub": None,
            "difference_rub": None,
            "difference_percent": None,
            "price_status": None,
            "price_status_label": None,
        }

    difference_rub = float(listing_price - predicted_price)
    difference_percent = float(difference_rub / predicted_price * 100)

    if difference_percent > 10:
        status = "overpriced"
        label = "Возможное завышение цены"
    elif difference_percent < -10:
        status = "underpriced"
        label = "Возможное занижение цены"
    else:
        status = "fair"
        label = "Цена близка к рыночной"

    return {
        "listing_price_rub": float(listing_price),
        "difference_rub": round(difference_rub, 2),
        "difference_percent": round(difference_percent, 2),
        "price_status": status,
        "price_status_label": label,
    }


class PredictionService:
    def __init__(self):
        self.model = self._load_model()
        self.features = self._load_features()
        self.feature_importances = self._load_feature_importances()
        self.geo = GeoFeatureBuilder()
        self.analogs = AnalogSearchService()
        logger.info("Prediction service initialized with %s model features.", len(self.features))

    def _load_model(self):
        if not MODEL_PATH.exists():
            raise DataSourceError("Файл модели не найден. Подготовьте модель перед запуском API.")
        return joblib.load(MODEL_PATH)

    def _load_features(self) -> list[str]:
        if hasattr(self.model, "feature_names_in_"):
            return [clean_feature_name(feature) for feature in self.model.feature_names_in_]

        if not FEATURES_PATH.exists():
            raise DataSourceError("Файл признаков модели не найден. Подготовьте model_input_features.txt.")

        with open(FEATURES_PATH, "r", encoding="utf-8") as file:
            return [clean_feature_name(line) for line in file if line.strip()]

    def _load_feature_importances(self) -> dict[str, float]:
        if not hasattr(self.model, "feature_importances_"):
            return {}

        return {
            feature: float(importance)
            for feature, importance in zip(self.features, self.model.feature_importances_)
        }

    def build_model_row(self, data: PredictionRequest) -> pd.DataFrame:
        raw_features = {
            "rooms": data.rooms,
            "total_area_m2": data.total_area_m2,
            "kitchen_area_m2": data.kitchen_area_m2,
            "floor": data.floor,
            "floors_total": data.floors_total,
            "lat": data.lat,
            "lon": data.lon,
            "object_type": data.object_type,
            "building_type": data.building_type,
            "floor_ratio": data.floor / data.floors_total,
            "is_first_floor": float(data.floor == 1),
            "is_last_floor": float(data.floor == data.floors_total),
        }

        raw_features.update(self.geo.build_geo_features(data.lat, data.lon))

        final_row = {feature: float(raw_features.get(feature, 0.0)) for feature in self.features}
        return pd.DataFrame([final_row], columns=self.features)

    def _predict_request_price(self, data: PredictionRequest) -> int:
        X = self.build_model_row(data)
        return int(round(float(self.model.predict(X)[0])))

    def _build_model_analogs(self, data: PredictionRequest, limit: int = 5) -> list[dict]:
        variants = [
            {"title": "Ближе по площади", "area_delta": -3, "floor_delta": -1, "lat_delta": 0.006, "lon_delta": -0.006},
            {"title": "Сопоставимый этаж", "area_delta": 2, "floor_delta": 0, "lat_delta": -0.005, "lon_delta": 0.007},
            {"title": "Больше площадь", "area_delta": 5, "floor_delta": 1, "lat_delta": 0.009, "lon_delta": 0.004},
            {"title": "Ближайшая альтернатива", "area_delta": -1, "floor_delta": 2, "lat_delta": -0.008, "lon_delta": -0.003},
            {"title": "Похожий профиль дома", "area_delta": 4, "floor_delta": -2, "lat_delta": 0.004, "lon_delta": 0.009},
        ]

        analogs = []
        for variant in variants:
            floor = min(max(1, data.floor + variant["floor_delta"]), data.floors_total)
            payload = {
                "rooms": data.rooms,
                "total_area_m2": min(max(5, data.total_area_m2 + variant["area_delta"]), 300),
                "kitchen_area_m2": min(max(0, data.kitchen_area_m2 + variant["area_delta"] * 0.25), 100),
                "floor": floor,
                "floors_total": data.floors_total,
                "lat": min(max(54.0, data.lat + variant["lat_delta"]), 59.0),
                "lon": min(max(41.0, data.lon + variant["lon_delta"]), 49.0),
                "object_type": data.object_type,
                "building_type": data.building_type,
            }

            try:
                analog_request = PredictionRequest(**payload)
            except ValidationError:
                continue

            price_rub = self._predict_request_price(analog_request)
            distance = self.analogs.distance_km(data, analog_request)
            area_score = abs(analog_request.total_area_m2 - data.total_area_m2) / data.total_area_m2
            rooms_score = abs(analog_request.rooms - data.rooms) * 0.2
            floor_score = abs(analog_request.floor - data.floor) * 0.02
            score = area_score + rooms_score + distance * 0.05 + floor_score

            analogs.append(
                {
                    "address": variant["title"],
                    "source": "model_generated",
                    "rooms": analog_request.rooms,
                    "total_area_m2": round(analog_request.total_area_m2, 1),
                    "kitchen_area_m2": round(analog_request.kitchen_area_m2, 1),
                    "floor": analog_request.floor,
                    "floors_total": analog_request.floors_total,
                    "building_type": analog_request.building_type,
                    "lat": round(analog_request.lat, 6),
                    "lon": round(analog_request.lon, 6),
                    "distance_km": round(distance, 2),
                    "price_rub": price_rub,
                    "price_mln_rub": round(price_rub / 1_000_000, 2),
                    "similarity_score": round(score, 4),
                }
            )

        analogs.sort(key=lambda item: item["similarity_score"])
        return analogs[:limit]

    def predict(self, data: PredictionRequest) -> PredictionResponse:
        try:
            X = self.build_model_row(data)
            prediction = float(self.model.predict(X)[0])
            price_rub = int(round(prediction))
            features_used = {key: float(value) for key, value in X.iloc[0].to_dict().items()}
            fairness = calculate_price_fairness(price_rub, data.listing_price_rub)
            analogs, analogs_status = self.analogs.find_analogs(data)
            if not analogs:
                analogs = self._build_model_analogs(data)
                analogs_status = "Показаны модельные аналоги: сопоставимые варианты объекта рассчитаны backend по тем же признакам и ML-модели."

            return PredictionResponse(
                price_rub=price_rub,
                price_mln_rub=round(price_rub / 1_000_000, 2),
                infrastructure=build_infrastructure_summary(features_used),
                location_analytics=build_location_analytics(features_used),
                factor_summary=build_factor_summary(data, features_used, self.feature_importances),
                explanation=build_explanation(
                    data,
                    features_used,
                    price_rub,
                    data.listing_price_rub,
                    analogs,
                ),
                analogs=analogs,
                analogs_status=analogs_status,
                features_used=features_used,
                **fairness,
            )
        except PredictionRuntimeError:
            raise
        except Exception as exc:
            logger.exception("Prediction service error: %s", exc)
            raise PredictionRuntimeError("Prediction failed.") from exc
