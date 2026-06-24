# © 2026 Вахнин А. Н.
# Система прогнозирования цен на недвижимость
# Разработано в рамках выпускной квалификационной работы

import math
from pathlib import Path

import pandas as pd

from app.schemas import PredictionRequest


BASE_DIR = Path(__file__).resolve().parents[1]
LISTINGS_PATH = BASE_DIR / "data" / "listings_reference.csv"

REQUIRED_COLUMNS = {"rooms", "total_area_m2", "lat", "lon", "floor", "building_type"}
OPTIONAL_COLUMNS = ["price_rub", "address", "object_type", "floors_total", "kitchen_area_m2"]

NO_DATA_STATUS = "База объектов для сравнения не подключена."
INVALID_DATA_STATUS = "База объектов для сравнения имеет неполную структуру."


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    earth_radius_km = 6371.0088
    lat1_rad, lon1_rad = math.radians(lat1), math.radians(lon1)
    lat2_rad, lon2_rad = math.radians(lat2), math.radians(lon2)
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    )
    return earth_radius_km * 2 * math.asin(math.sqrt(a))


class AnalogSearchService:
    def __init__(self, path: Path = LISTINGS_PATH):
        self.path = path
        self.status: str | None = None
        self.data = self._load_data()

    @staticmethod
    def distance_km(first: PredictionRequest, second: PredictionRequest) -> float:
        return haversine_km(first.lat, first.lon, second.lat, second.lon)

    def _load_data(self) -> pd.DataFrame | None:
        if not self.path.exists():
            self.status = NO_DATA_STATUS
            return None

        data = pd.read_csv(self.path)
        if not REQUIRED_COLUMNS.issubset(set(data.columns)):
            self.status = INVALID_DATA_STATUS
            return None

        self.status = None
        return data

    def find_analogs(self, request: PredictionRequest, limit: int = 5) -> tuple[list[dict], str | None]:
        if self.data is None or self.data.empty:
            return [], self.status

        records = []
        for _, row in self.data.iterrows():
            geo_distance = haversine_km(request.lat, request.lon, float(row["lat"]), float(row["lon"]))
            area_score = abs(float(row["total_area_m2"]) - request.total_area_m2) / request.total_area_m2
            rooms_score = abs(float(row["rooms"]) - request.rooms) * 0.2
            floor_score = abs(float(row["floor"]) - request.floor) * 0.02
            building_score = 0.15 if float(row["building_type"]) != request.building_type else 0.0
            score = area_score + rooms_score + geo_distance * 0.05 + floor_score + building_score

            analog = {
                "source": "reference_dataset",
                "rooms": float(row["rooms"]),
                "total_area_m2": float(row["total_area_m2"]),
                "floor": float(row["floor"]),
                "building_type": float(row["building_type"]),
                "lat": float(row["lat"]),
                "lon": float(row["lon"]),
                "distance_km": round(geo_distance, 2),
                "similarity_score": round(score, 4),
            }

            for column in OPTIONAL_COLUMNS:
                if column in row and pd.notna(row[column]):
                    value = row[column]
                    analog[column] = float(value) if isinstance(value, (int, float)) else str(value)

            records.append(analog)

        records.sort(key=lambda item: item["similarity_score"])
        return records[:limit], self.status
