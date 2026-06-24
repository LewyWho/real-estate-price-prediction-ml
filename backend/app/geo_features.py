# © 2026 Вахнин А. Н.
# Система прогнозирования цен на недвижимость
# Разработано в рамках выпускной квалификационной работы

import math
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

from app.errors import DataSourceError


BASE_DIR = Path(__file__).resolve().parents[2]
POIS_PATH = BASE_DIR / "data" / "infrastructure_points_nizhny_novgorod.csv"
EARTH_RADIUS_KM = 6371.0088

POI_RADII_KM = {
    "metro": 1.5,
    "school": 1.0,
    "kindergarten": 1.0,
    "hospital": 2.0,
    "pharmacy": 1.0,
    "shop": 1.0,
}


class GeoFeatureBuilder:
    def __init__(self):
        self.pois = self._load_pois()
        self.trees = {}
        self._build_trees()

    def _load_pois(self) -> pd.DataFrame:
        if not POIS_PATH.exists():
            raise DataSourceError(
                "Файл OSM-инфраструктуры не найден. Подготовьте data/infrastructure_points_nizhny_novgorod.csv перед запуском API."
            )

        pois = pd.read_csv(POIS_PATH)
        required_columns = {"type", "lat", "lon"}
        if not required_columns.issubset(set(pois.columns)):
            raise DataSourceError(
                "Файл OSM-инфраструктуры имеет некорректную структуру. Нужны колонки type, lat, lon."
            )

        return pois.dropna(subset=["type", "lat", "lon"]).copy()

    def _build_trees(self) -> None:
        for poi_type in POI_RADII_KM:
            subset = self.pois[self.pois["type"] == poi_type].copy()
            if subset.empty:
                continue

            coords_rad = np.radians(subset[["lat", "lon"]].values)
            self.trees[poi_type] = {
                "tree": BallTree(coords_rad, metric="haversine"),
                "data": subset,
            }

    @staticmethod
    def is_nizhny_novgorod_by_coords(lat: float, lon: float) -> float:
        return float(56.15 <= lat <= 56.45 and 43.65 <= lon <= 44.15)

    def nearest_and_count(self, lat: float, lon: float, poi_type: str, radius_km: float):
        if poi_type not in self.trees:
            return 999.0, 0.0

        point_rad = np.radians([[lat, lon]])
        tree = self.trees[poi_type]["tree"]

        dist, _ = tree.query(point_rad, k=1)
        nearest_km = float(dist[0][0] * EARTH_RADIUS_KM)

        radius_rad = radius_km / EARTH_RADIUS_KM
        count = tree.query_radius(point_rad, r=radius_rad, count_only=True)

        return nearest_km, float(count[0])

    def build_geo_features(self, lat: float, lon: float):
        nearest_metro, metro_count = self.nearest_and_count(lat, lon, "metro", POI_RADII_KM["metro"])
        nearest_school, school_count = self.nearest_and_count(lat, lon, "school", POI_RADII_KM["school"])
        nearest_kindergarten, kindergarten_count = self.nearest_and_count(
            lat, lon, "kindergarten", POI_RADII_KM["kindergarten"]
        )
        nearest_hospital, hospital_count = self.nearest_and_count(
            lat, lon, "hospital", POI_RADII_KM["hospital"]
        )
        nearest_pharmacy, pharmacy_count = self.nearest_and_count(
            lat, lon, "pharmacy", POI_RADII_KM["pharmacy"]
        )
        nearest_shop, shop_count = self.nearest_and_count(lat, lon, "shop", POI_RADII_KM["shop"])

        return {
            "is_nizhny_novgorod_by_coords": self.is_nizhny_novgorod_by_coords(lat, lon),
            "nearest_metro_km": nearest_metro,
            "metro_count_1_5km": metro_count,
            "nearest_school_km": nearest_school,
            "school_count_1_0km": school_count,
            "nearest_kindergarten_km": nearest_kindergarten,
            "kindergarten_count_1_0km": kindergarten_count,
            "nearest_hospital_km": nearest_hospital,
            "hospital_count_2_0km": hospital_count,
            "nearest_pharmacy_km": nearest_pharmacy,
            "pharmacy_count_1_0km": pharmacy_count,
            "nearest_shop_km": nearest_shop,
            "shop_count_1_0km": shop_count,
            "has_metro_1_5km": float(metro_count > 0),
            "log_metro_count_1_5km": math.log1p(metro_count),
            "log_school_count_1_0km": math.log1p(school_count),
            "log_kindergarten_count_1_0km": math.log1p(kindergarten_count),
            "log_hospital_count_2_0km": math.log1p(hospital_count),
            "log_pharmacy_count_1_0km": math.log1p(pharmacy_count),
            "log_shop_count_1_0km": math.log1p(shop_count),
        }
