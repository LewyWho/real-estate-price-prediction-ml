/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import type { PredictionResponse } from "../api";

type Props = {
  result: PredictionResponse;
};

const fallbackConfig = [
  { key: "metro", label: "Метро", nearest: "nearest_metro_km", count: "metro_count_1_5km", radius: 1.5 },
  { key: "school", label: "Школы", nearest: "nearest_school_km", count: "school_count_1_0km", radius: 1 },
  {
    key: "kindergarten",
    label: "Детские сады",
    nearest: "nearest_kindergarten_km",
    count: "kindergarten_count_1_0km",
    radius: 1,
  },
  {
    key: "hospital",
    label: "Больницы и клиники",
    nearest: "nearest_hospital_km",
    count: "hospital_count_2_0km",
    radius: 2,
  },
  { key: "pharmacy", label: "Аптеки", nearest: "nearest_pharmacy_km", count: "pharmacy_count_1_0km", radius: 1 },
  { key: "shop", label: "Магазины", nearest: "nearest_shop_km", count: "shop_count_1_0km", radius: 1 },
];

export function InfrastructureCard({ result }: Props) {
  const features = result.features_used ?? {};

  const items = fallbackConfig.map((item) => {
    const backendItem = result.infrastructure?.[item.key];
    return {
      key: item.key,
      label: backendItem?.label ?? item.label,
      nearest: backendItem?.nearest_km ?? features[item.nearest],
      count: backendItem?.count_radius ?? features[item.count],
      radius: backendItem?.radius_km ?? item.radius,
    };
  });

  return (
    <article className="analyticsCard">
      <span className="sectionKicker">Инфраструктура рядом</span>
      <h3>Доступность городской среды</h3>
      <div className="infraGrid">
        {items.map((item) => (
          <div className="infraItem" key={item.key}>
            <span>{item.label}</span>
            <strong>
              {Number.isFinite(item.nearest) ? `${Number(item.nearest).toFixed(2)} км` : "нет данных"}
            </strong>
            <small>
              В радиусе {item.radius} км: {Math.round(Number(item.count ?? 0))}
            </small>
          </div>
        ))}
      </div>
    </article>
  );
}
