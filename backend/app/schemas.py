# © 2026 Вахнин А. Н.
# Система прогнозирования цен на недвижимость
# Разработано в рамках выпускной квалификационной работы

from typing import Any

from pydantic import BaseModel, Field, model_validator


class PredictionRequest(BaseModel):
    rooms: float = Field(ge=0, le=10)
    total_area_m2: float = Field(ge=5, le=300)
    kitchen_area_m2: float = Field(ge=0, le=100)

    floor: float = Field(ge=1, le=100)
    floors_total: float = Field(ge=1, le=100)

    lat: float = Field(ge=54.0, le=59.0)
    lon: float = Field(ge=41.0, le=49.0)

    object_type: float = Field(ge=0, le=10)
    building_type: float = Field(ge=0, le=10)
    listing_price_rub: float | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_floor(self):
        if self.floor > self.floors_total:
            raise ValueError("Этаж квартиры не может быть выше этажности дома.")
        return self


class ExplanationFactor(BaseModel):
    name: str
    category: str
    impact: str
    level: str
    description: str
    details: str


class ExplanationReasoningItem(BaseModel):
    title: str
    text: str


class ExplanationRiskFlag(BaseModel):
    type: str
    title: str
    text: str


class ExplanationResponse(BaseModel):
    summary: str
    main_factors: list[ExplanationFactor]
    price_reasoning: list[ExplanationReasoningItem]
    risk_flags: list[ExplanationRiskFlag]


class PredictionResponse(BaseModel):
    price_rub: int
    price_mln_rub: float
    listing_price_rub: float | None
    difference_rub: float | None
    difference_percent: float | None
    price_status: str | None
    price_status_label: str | None
    infrastructure: dict[str, Any]
    location_analytics: dict[str, Any]
    factor_summary: list[dict[str, Any]]
    explanation: ExplanationResponse
    analogs: list[dict[str, Any]]
    analogs_status: str | None = None
    features_used: dict[str, float]
