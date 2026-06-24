import time
from pathlib import Path

import pandas as pd
import requests


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

OUTPUT_PATH = DATA_DIR / "infrastructure_points_nizhny_novgorod.csv"

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.openstreetmap.ru/api/interpreter",
]

HEADERS = {
    "User-Agent": "real-estate-price-prediction-diploma/1.0",
    "Content-Type": "text/plain; charset=utf-8",
}

OSM_QUERIES = {
    "school": [
        'node["amenity"="school"](area.searchArea);',
        'way["amenity"="school"](area.searchArea);',
        'relation["amenity"="school"](area.searchArea);',
    ],
    "kindergarten": [
        'node["amenity"="kindergarten"](area.searchArea);',
        'way["amenity"="kindergarten"](area.searchArea);',
        'relation["amenity"="kindergarten"](area.searchArea);',
    ],
    "hospital": [
        'node["amenity"="hospital"](area.searchArea);',
        'way["amenity"="hospital"](area.searchArea);',
        'relation["amenity"="hospital"](area.searchArea);',
        'node["amenity"="clinic"](area.searchArea);',
        'way["amenity"="clinic"](area.searchArea);',
        'relation["amenity"="clinic"](area.searchArea);',
    ],
    "pharmacy": [
        'node["amenity"="pharmacy"](area.searchArea);',
        'way["amenity"="pharmacy"](area.searchArea);',
        'relation["amenity"="pharmacy"](area.searchArea);',
    ],
    "shop": [
        'node["shop"="supermarket"](area.searchArea);',
        'way["shop"="supermarket"](area.searchArea);',
        'relation["shop"="supermarket"](area.searchArea);',
        'node["shop"="convenience"](area.searchArea);',
        'way["shop"="convenience"](area.searchArea);',
        'relation["shop"="convenience"](area.searchArea);',
    ],
    "metro": [
        'node["railway"="station"]["station"="subway"](area.searchArea);',
        'way["railway"="station"]["station"="subway"](area.searchArea);',
        'relation["railway"="station"]["station"="subway"](area.searchArea);',
        'node["railway"="subway_entrance"](area.searchArea);',
    ],
}


MANUAL_METRO = [
    ("Горьковская", 56.313786, 43.994458),
    ("Московская", 56.321118, 43.945715),
    ("Чкаловская", 56.310198, 43.937733),
    ("Ленинская", 56.296620, 43.936286),
    ("Заречная", 56.284182, 43.928800),
    ("Двигатель Революции", 56.276583, 43.921910),
    ("Пролетарская", 56.268522, 43.913542),
    ("Автозаводская", 56.258465, 43.901647),
    ("Комсомольская", 56.252040, 43.891176),
    ("Кировская", 56.246639, 43.878346),
    ("Парк культуры", 56.240334, 43.869658),
    ("Стрелка", 56.333581, 43.956284),
    ("Буревестник", 56.345024, 43.881922),
    ("Бурнаковская", 56.336744, 43.911661),
    ("Канавинская", 56.325901, 43.927613),
]


def build_query(osm_filters: list[str]) -> str:
    body = "\n".join(osm_filters)

    return f"""
[out:json][timeout:240];

area
  ["name"="Нижегородская область"]
  ["boundary"="administrative"]
  ["admin_level"="4"]->.searchArea;

(
{body}
);

out center tags;
"""


def extract_lat_lon(element: dict):
    if "lat" in element and "lon" in element:
        return element["lat"], element["lon"]

    center = element.get("center")
    if center and "lat" in center and "lon" in center:
        return center["lat"], center["lon"]

    return None, None


def request_overpass(query: str):
    last_error = None

    for endpoint in OVERPASS_ENDPOINTS:
        for attempt in range(1, 4):
            try:
                print(f"Запрос к {endpoint}, попытка {attempt}")

                response = requests.post(
                    endpoint,
                    data=query.encode("utf-8"),
                    headers=HEADERS,
                    timeout=300,
                )

                if response.status_code != 200:
                    print("HTTP status:", response.status_code)
                    print("Ответ Overpass:")
                    print(response.text[:700])

                response.raise_for_status()
                return response.json()

            except Exception as error:
                last_error = error
                print(f"Ошибка запроса: {error}")
                time.sleep(8 * attempt)

    raise RuntimeError(f"Не удалось получить данные Overpass: {last_error}")


def save_rows(rows: list[dict]):
    df = pd.DataFrame(rows)

    if df.empty:
        return

    df = df.drop_duplicates(subset=["type", "osm_id", "lat", "lon"])
    df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

    print("-" * 80)
    print(f"Промежуточно сохранено: {OUTPUT_PATH}")
    print(df["type"].value_counts())


def add_manual_metro(rows: list[dict]):
    existing_names = {
        str(row.get("name", "")).strip().lower()
        for row in rows
        if row.get("type") == "metro"
    }

    added = 0

    for index, (name, lat, lon) in enumerate(MANUAL_METRO, start=1):
        if name.lower() in existing_names:
            continue

        rows.append({
            "type": "metro",
            "osm_id": f"manual_metro_{index}",
            "osm_element_type": "manual",
            "name": name,
            "lat": lat,
            "lon": lon,
        })

        added += 1

    print(f"Метро добавлено вручную: {added}")


def parse_osm():
    rows = []

    for poi_type, filters in OSM_QUERIES.items():
        print("=" * 80)
        print(f"Загрузка OSM: {poi_type}")

        try:
            query = build_query(filters)
            data = request_overpass(query)
            elements = data.get("elements", [])

            for element in elements:
                lat, lon = extract_lat_lon(element)

                if lat is None or lon is None:
                    continue

                tags = element.get("tags", {})

                rows.append({
                    "type": poi_type,
                    "osm_id": element.get("id"),
                    "osm_element_type": element.get("type"),
                    "name": tags.get("name", ""),
                    "lat": lat,
                    "lon": lon,
                })

            print(f"Получено объектов {poi_type}: {len(elements)}")

        except Exception as error:
            print(f"Категория {poi_type} не скачалась: {error}")

            if poi_type == "metro":
                add_manual_metro(rows)
            else:
                print("Продолжаю парсинг остальных категорий.")

        save_rows(rows)
        time.sleep(10)

    add_manual_metro(rows)
    save_rows(rows)

    print("=" * 80)
    print("Готово.")
    print(f"Файл: {OUTPUT_PATH}")


if __name__ == "__main__":
    parse_osm()
