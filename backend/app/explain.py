# © 2026 Вахнин А. Н.
# Система прогнозирования цен на недвижимость
# Разработано в рамках выпускной квалификационной работы

from app.schemas import PredictionRequest


INFRASTRUCTURE_CONFIG = {
    "metro": {
        "label": "Метро",
        "nearest_key": "nearest_metro_km",
        "count_key": "metro_count_1_5km",
        "radius_km": 1.5,
    },
    "school": {
        "label": "Школы",
        "nearest_key": "nearest_school_km",
        "count_key": "school_count_1_0km",
        "radius_km": 1.0,
    },
    "kindergarten": {
        "label": "Детские сады",
        "nearest_key": "nearest_kindergarten_km",
        "count_key": "kindergarten_count_1_0km",
        "radius_km": 1.0,
    },
    "hospital": {
        "label": "Больницы и клиники",
        "nearest_key": "nearest_hospital_km",
        "count_key": "hospital_count_2_0km",
        "radius_km": 2.0,
    },
    "pharmacy": {
        "label": "Аптеки",
        "nearest_key": "nearest_pharmacy_km",
        "count_key": "pharmacy_count_1_0km",
        "radius_km": 1.0,
    },
    "shop": {
        "label": "Магазины",
        "nearest_key": "nearest_shop_km",
        "count_key": "shop_count_1_0km",
        "radius_km": 1.0,
    },
}

FACTOR_GROUPS = {
    "area": {
        "name": "Площадь объекта",
        "tokens": ["total_area", "kitchen_area", "rooms"],
        "description": "Площадь и комнатность формируют базовый масштаб стоимости объекта.",
    },
    "location": {
        "name": "Расположение",
        "tokens": ["lat", "lon", "is_nizhny"],
        "description": "Координаты учитывают пространственное положение объекта внутри региона.",
    },
    "floor": {
        "name": "Этаж",
        "tokens": ["floor", "floors_total", "floor_ratio", "first_floor", "last_floor"],
        "description": "Модель учитывает этаж, этажность дома, первый и последний этаж.",
    },
    "infrastructure": {
        "name": "Инфраструктура",
        "tokens": ["metro", "school", "kindergarten", "hospital", "pharmacy", "shop"],
        "description": "Учитывается доступность метро, школ, детских садов, медицинских объектов, аптек и магазинов.",
    },
    "building": {
        "name": "Тип объекта и дома",
        "tokens": ["building_type", "object_type"],
        "description": "Тип объекта и конструктивный тип здания используются как структурные признаки.",
    },
}


def _rounded(value: float | None, digits: int = 2):
    if value is None:
        return None
    return round(float(value), digits)


def _safe_float(features: dict[str, float], key: str, default: float = 0.0) -> float:
    value = features.get(key, default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def build_infrastructure_summary(features_used: dict[str, float]) -> dict:
    summary = {}

    for key, config in INFRASTRUCTURE_CONFIG.items():
        nearest = features_used.get(config["nearest_key"])
        count = features_used.get(config["count_key"], 0.0)
        summary[key] = {
            "nearest_km": _rounded(nearest),
            "count_radius": int(round(float(count))),
            "radius_km": config["radius_km"],
            "label": config["label"],
        }

    return summary


def build_location_analytics(features_used: dict[str, float]) -> dict:
    has_metro = _safe_float(features_used, "has_metro_1_5km") == 1
    nearest_metro = _safe_float(features_used, "nearest_metro_km", 999.0)
    school_count = _safe_float(features_used, "school_count_1_0km")
    kindergarten_count = _safe_float(features_used, "kindergarten_count_1_0km")
    shop_count = _safe_float(features_used, "shop_count_1_0km")
    hospital_count = _safe_float(features_used, "hospital_count_2_0km")
    pharmacy_count = _safe_float(features_used, "pharmacy_count_1_0km")

    if has_metro:
        transport = {
            "status": "good",
            "label": "Хорошая транспортная доступность",
            "description": "В радиусе 1,5 км есть станция метро.",
        }
    elif nearest_metro <= 5:
        transport = {
            "status": "medium",
            "label": "Средняя транспортная доступность",
            "description": "Метро находится в пределах умеренной удалённости.",
        }
    else:
        transport = {
            "status": "limited",
            "label": "Ограниченная доступность метро",
            "description": "Поблизости не найдено метро в радиусе 1,5 км.",
        }

    social_score = school_count + kindergarten_count
    if social_score >= 3:
        social = {
            "status": "good",
            "label": "Развитая социальная инфраструктура",
            "description": "Рядом достаточно школ и детских садов.",
        }
    elif social_score >= 1:
        social = {
            "status": "medium",
            "label": "Базовая социальная инфраструктура",
            "description": "Вблизи есть отдельные школы или детские сады.",
        }
    else:
        social = {
            "status": "limited",
            "label": "Ограниченная социальная инфраструктура",
            "description": "В ближайшем радиусе мало образовательных объектов.",
        }

    if shop_count >= 10:
        commerce = {
            "status": "good",
            "label": "Высокая доступность торговли",
            "description": "В радиусе 1 км найдено много магазинов.",
        }
    elif shop_count >= 3:
        commerce = {
            "status": "medium",
            "label": "Средняя доступность торговли",
            "description": "Рядом есть несколько магазинов.",
        }
    else:
        commerce = {
            "status": "limited",
            "label": "Ограниченная доступность торговли",
            "description": "В ближайшем радиусе найдено мало магазинов.",
        }

    if hospital_count >= 2 or pharmacy_count >= 3:
        medical = {
            "status": "good",
            "label": "Хорошая медицинская доступность",
            "description": "Рядом есть медицинские объекты или несколько аптек.",
        }
    elif hospital_count >= 1 or pharmacy_count >= 1:
        medical = {
            "status": "medium",
            "label": "Базовая медицинская доступность",
            "description": "Вблизи есть отдельные медицинские объекты или аптеки.",
        }
    else:
        medical = {
            "status": "limited",
            "label": "Ограниченная медицинская доступность",
            "description": "Поблизости мало медицинской инфраструктуры.",
        }

    return {
        "transport": transport,
        "social": social,
        "commerce": commerce,
        "medical": medical,
    }


def _group_importance(feature_importances: dict[str, float] | None) -> dict[str, float]:
    if not feature_importances:
        return {}

    grouped = {key: 0.0 for key in FACTOR_GROUPS}
    for feature, importance in feature_importances.items():
        feature_name = feature.lower()
        for group_key, group in FACTOR_GROUPS.items():
            if any(token in feature_name for token in group["tokens"]):
                grouped[group_key] += float(importance)
                break

    total = sum(grouped.values())
    if total <= 0:
        return {}

    return {key: round(value / total * 100, 1) for key, value in grouped.items()}


def _fallback_importance(input_data: PredictionRequest, features_used: dict[str, float]) -> dict[str, float]:
    infra_count = (
        _safe_float(features_used, "school_count_1_0km")
        + _safe_float(features_used, "kindergarten_count_1_0km")
        + _safe_float(features_used, "shop_count_1_0km")
        + _safe_float(features_used, "pharmacy_count_1_0km")
    )
    first_or_last = input_data.floor == 1 or input_data.floor == input_data.floors_total

    raw = {
        "area": 32.0 if input_data.total_area_m2 > 45 else 26.0,
        "location": 24.0,
        "floor": 16.0 if first_or_last else 11.0,
        "infrastructure": 22.0 if infra_count >= 5 else 16.0,
        "building": 10.0,
    }
    total = sum(raw.values())
    return {key: round(value / total * 100, 1) for key, value in raw.items()}


def build_factor_summary(
    input_data: PredictionRequest,
    features_used: dict[str, float],
    feature_importances: dict[str, float] | None = None,
) -> list[dict]:
    percentages = _group_importance(feature_importances) or _fallback_importance(input_data, features_used)

    factors = []
    for group_key, group in FACTOR_GROUPS.items():
        impact_percent = percentages.get(group_key, 0.0)
        if impact_percent >= 25:
            status = "high"
        elif impact_percent >= 10:
            status = "medium"
        else:
            status = "low"

        factors.append(
            {
                "name": group["name"],
                "status": status,
                "impact_percent": impact_percent,
                "description": group["description"],
            }
        )

    factors.sort(key=lambda item: item["impact_percent"], reverse=True)
    return factors


def _price_status(predicted_price: int, listing_price_rub: float | None) -> str | None:
    if listing_price_rub is None:
        return None

    difference_percent = (listing_price_rub - predicted_price) / predicted_price * 100
    if difference_percent > 10:
        return "overpriced"
    if difference_percent < -10:
        return "underpriced"
    return "fair"


def _factor(
    name: str,
    category: str,
    impact: str,
    level: str,
    description: str,
    details: str,
) -> dict:
    return {
        "name": name,
        "category": category,
        "impact": impact,
        "level": level,
        "description": description,
        "details": details,
    }


def build_explanation(
    input_data: PredictionRequest,
    features_used: dict[str, float],
    predicted_price: int,
    listing_price_rub: float | None = None,
    analogs: list[dict] | None = None,
) -> dict:
    factors = []

    if input_data.total_area_m2 < 30:
        area_impact = "negative"
        area_level = "medium"
        area_details = "Площадь меньше 30 м2 может ограничивать сценарии использования и круг покупателей."
    elif input_data.total_area_m2 <= 60:
        area_impact = "positive"
        area_level = "high"
        area_details = "Площадь находится в массовом ликвидном диапазоне для квартир."
    else:
        area_impact = "positive"
        area_level = "high"
        area_details = "Большая площадь расширяет функциональность объекта, но может относиться к более дорогому сегменту."

    factors.append(
        _factor(
            "Площадь объекта",
            "object",
            area_impact,
            area_level,
            "Общая площадь является одним из базовых факторов оценки, так как напрямую связана с полезностью объекта и общей стоимостью.",
            area_details,
        )
    )

    if input_data.rooms == 0:
        rooms_details = "Объект относится к формату студии или свободной планировки; спрос зависит от конкретного сценария покупки."
        rooms_impact = "neutral"
        rooms_level = "medium"
    elif input_data.rooms == 1:
        rooms_details = "Однокомнатные квартиры часто относятся к ликвидному массовому сегменту."
        rooms_impact = "positive"
        rooms_level = "high"
    elif input_data.rooms in (2, 3):
        rooms_details = "Количество комнат соответствует семейному сегменту спроса."
        rooms_impact = "positive"
        rooms_level = "high"
    else:
        rooms_details = "Большое количество комнат может относить объект к более узкому сегменту спроса."
        rooms_impact = "neutral"
        rooms_level = "medium"

    factors.append(
        _factor(
            "Количество комнат",
            "object",
            rooms_impact,
            rooms_level,
            "Количество комнат помогает интерпретировать сегмент спроса и функциональность квартиры.",
            rooms_details,
        )
    )

    is_first_floor = _safe_float(features_used, "is_first_floor") == 1
    is_last_floor = _safe_float(features_used, "is_last_floor") == 1
    floor_ratio = _safe_float(features_used, "floor_ratio", input_data.floor / input_data.floors_total)
    if is_first_floor:
        floor_impact = "negative"
        floor_level = "medium"
        floor_details = "Первый этаж может снижать привлекательность объекта для части покупателей."
    elif is_last_floor:
        floor_impact = "neutral"
        floor_level = "medium"
        floor_details = "Последний этаж может по-разному восприниматься покупателями в зависимости от состояния дома."
    elif 0.3 <= floor_ratio <= 0.8:
        floor_impact = "positive"
        floor_level = "high"
        floor_details = "Этаж находится в среднем диапазоне относительно общей этажности дома."
    else:
        floor_impact = "neutral"
        floor_level = "medium"
        floor_details = "Этаж учитывается относительно общей этажности дома как фактор ликвидности."

    factors.append(
        _factor(
            "Этаж и этажность",
            "building",
            floor_impact,
            floor_level,
            "Система учитывает этаж объекта относительно общей этажности дома, так как этот параметр может влиять на ликвидность квартиры.",
            floor_details,
        )
    )

    factors.append(
        _factor(
            "Тип дома",
            "building",
            "neutral",
            "medium",
            "Тип здания используется как структурный параметр объекта и учитывается моделью при формировании оценки.",
            f"В расчёте использовано значение типа дома: {input_data.building_type:g}.",
        )
    )

    is_nizhny = _safe_float(features_used, "is_nizhny_novgorod_by_coords") == 1
    factors.append(
        _factor(
            "Расположение",
            "location",
            "positive" if is_nizhny else "neutral",
            "high" if is_nizhny else "medium",
            "Координаты объекта используются для учёта пространственного положения внутри Нижегородской области.",
            "Объект расположен в зоне Нижнего Новгорода." if is_nizhny else "Объект расположен за пределами центральной зоны Нижнего Новгорода.",
        )
    )

    school_count = _safe_float(features_used, "school_count_1_0km")
    kindergarten_count = _safe_float(features_used, "kindergarten_count_1_0km")
    social_count = school_count + kindergarten_count
    nearest_school = _safe_float(features_used, "nearest_school_km", 999.0)
    nearest_kindergarten = _safe_float(features_used, "nearest_kindergarten_km", 999.0)
    if social_count >= 3:
        social_impact, social_level = "positive", "high"
    elif social_count >= 1:
        social_impact, social_level = "positive", "medium"
    else:
        social_impact, social_level = "neutral", "low"
    factors.append(
        _factor(
            "Социальная инфраструктура",
            "infrastructure",
            social_impact,
            social_level,
            "Система учитывает доступность школ и детских садов как часть инфраструктурного окружения.",
            f"В радиусе 1 км найдено школ: {int(school_count)}, детских садов: {int(kindergarten_count)}. Ближайшая школа: {nearest_school:.2f} км, ближайший детский сад: {nearest_kindergarten:.2f} км.",
        )
    )

    shop_count = _safe_float(features_used, "shop_count_1_0km")
    pharmacy_count = _safe_float(features_used, "pharmacy_count_1_0km")
    nearest_shop = _safe_float(features_used, "nearest_shop_km", 999.0)
    nearest_pharmacy = _safe_float(features_used, "nearest_pharmacy_km", 999.0)
    if shop_count >= 10:
        commerce_impact, commerce_level = "positive", "high"
    elif shop_count >= 3:
        commerce_impact, commerce_level = "positive", "medium"
    else:
        commerce_impact, commerce_level = "neutral", "low"
    factors.append(
        _factor(
            "Коммерческая и бытовая инфраструктура",
            "infrastructure",
            commerce_impact,
            commerce_level,
            "Магазины и аптеки рядом с объектом отражают повседневную доступность городской среды.",
            f"В радиусе 1 км найдено магазинов: {int(shop_count)}, аптек: {int(pharmacy_count)}. Ближайший магазин: {nearest_shop:.2f} км, ближайшая аптека: {nearest_pharmacy:.2f} км.",
        )
    )

    has_metro = _safe_float(features_used, "has_metro_1_5km") == 1
    nearest_metro = _safe_float(features_used, "nearest_metro_km", 999.0)
    metro_count = _safe_float(features_used, "metro_count_1_5km")
    if has_metro:
        transport_impact, transport_level = "positive", "high"
    elif nearest_metro <= 5:
        transport_impact, transport_level = "neutral", "medium"
    else:
        transport_impact, transport_level = "neutral", "low"
    factors.append(
        _factor(
            "Транспортная доступность",
            "transport",
            transport_impact,
            transport_level,
            "Доступность метро используется как один из признаков транспортной связности локации.",
            f"Станций метро в радиусе 1,5 км: {int(metro_count)}. Ближайшее метро: {nearest_metro:.2f} км.",
        )
    )

    status = _price_status(predicted_price, listing_price_rub)
    summary = (
        "Оценка сформирована на основе характеристик квартиры, её положения на территории Нижегородской области "
        "и доступности инфраструктуры. Наибольшее значение для интерпретации результата имеют площадь объекта, "
        "расположение, этажность и инфраструктурное окружение. Полученная стоимость является ориентировочной "
        "рыночной оценкой и должна использоваться как аналитический ориентир."
    )
    if status == "overpriced":
        summary += " Цена объявления выше прогнозной оценки, что может указывать на завышение стоимости."
    elif status == "underpriced":
        summary += " Цена объявления ниже прогнозной оценки, что может указывать на потенциально привлекательное предложение или неполноту исходных данных."
    elif status == "fair":
        summary += " Цена объявления находится близко к прогнозной рыночной оценке."

    reasoning = [
        {
            "title": "Характеристики объекта",
            "text": "Модель учитывает площадь, количество комнат, этаж и этажность дома как базовые параметры квартиры.",
        },
        {
            "title": "Географическое положение",
            "text": "Координаты объекта используются для учёта пространственных различий внутри Нижегородской области.",
        },
        {
            "title": "Инфраструктурное окружение",
            "text": "Для объекта рассчитаны расстояния до школ, детских садов, медицинских организаций, аптек, магазинов и метро по данным OSM.",
        },
    ]
    if listing_price_rub is not None:
        reasoning.append(
            {
                "title": "Сравнение с ценой объявления",
                "text": "Система сравнивает цену объявления с прогнозом и определяет возможное завышение или занижение.",
            }
        )
    if analogs:
        reasoning.append(
            {
                "title": "Сопоставимые объекты",
                "text": "Блок аналогов помогает сопоставить объект с похожими вариантами по площади, этажу, расположению и расчётной стоимости.",
            }
        )

    risks = []
    if input_data.total_area_m2 < 20:
        risks.append(
            {
                "type": "warning",
                "title": "Небольшая площадь объекта",
                "text": "Небольшая площадь объекта может ограничивать круг покупателей.",
            }
        )
    if input_data.floor == 1:
        risks.append(
            {
                "type": "warning",
                "title": "Первый этаж",
                "text": "Первый этаж может снижать привлекательность объекта для части покупателей.",
            }
        )
    if input_data.floor == input_data.floors_total:
        risks.append(
            {
                "type": "info",
                "title": "Последний этаж",
                "text": "Последний этаж может по-разному восприниматься покупателями в зависимости от состояния дома.",
            }
        )
    if shop_count == 0:
        risks.append(
            {
                "type": "info",
                "title": "Магазины рядом не найдены",
                "text": "В радиусе 1 км не найдено магазинов по данным OSM.",
            }
        )
    if school_count == 0 and kindergarten_count == 0:
        risks.append(
            {
                "type": "info",
                "title": "Ограниченная социальная инфраструктура",
                "text": "Социальная инфраструктура в ближайшем окружении ограничена.",
            }
        )
    if status == "overpriced":
        risks.append(
            {
                "type": "warning",
                "title": "Цена выше расчётной оценки",
                "text": "Цена объявления заметно выше расчётной оценки.",
            }
        )
    elif status == "fair":
        risks.append(
            {
                "type": "success",
                "title": "Цена близка к расчётной оценке",
                "text": "Цена объявления близка к прогнозной рыночной оценке.",
            }
        )

    if not risks:
        risks.append(
            {
                "type": "success",
                "title": "Критичных особенностей не выявлено",
                "text": "По введённым параметрам и данным OSM не выявлено выраженных предупреждающих факторов.",
            }
        )

    return {
        "summary": summary,
        "main_factors": factors,
        "price_reasoning": reasoning,
        "risk_flags": risks,
    }
