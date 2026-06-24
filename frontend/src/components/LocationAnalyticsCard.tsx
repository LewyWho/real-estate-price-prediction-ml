/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import type { LocationAnalyticsItem, PredictionResponse } from "../api";

type Props = {
  result: PredictionResponse;
};

const labels = {
  transport: "Транспортная доступность",
  social: "Социальная инфраструктура",
  commerce: "Коммерческая инфраструктура",
  medical: "Медицинская инфраструктура",
};

function statusLabel(status: string) {
  if (status === "good") {
    return "Хорошая доступность";
  }
  if (status === "limited") {
    return "Ограниченная доступность";
  }
  return "Средняя доступность";
}

function fallbackAnalytics(features: Record<string, number>): Record<string, LocationAnalyticsItem> {
  const metro = features.has_metro_1_5km === 1 || (features.nearest_metro_km ?? 999) <= 5;
  const socialCount = (features.school_count_1_0km ?? 0) + (features.kindergarten_count_1_0km ?? 0);
  const shopCount = features.shop_count_1_0km ?? 0;
  const medicalCount = (features.hospital_count_2_0km ?? 0) + (features.pharmacy_count_1_0km ?? 0);

  return {
    transport: {
      status: metro ? "medium" : "limited",
      label: metro ? "Средняя транспортная доступность" : "Ограниченная доступность метро",
      description: "Оценка построена по удалённости метро и наличию станции в радиусе 1,5 км.",
    },
    social: {
      status: socialCount >= 3 ? "good" : socialCount >= 1 ? "medium" : "limited",
      label: statusLabel(socialCount >= 3 ? "good" : socialCount >= 1 ? "medium" : "limited"),
      description: "Учитывается количество школ и детских садов рядом с объектом.",
    },
    commerce: {
      status: shopCount >= 10 ? "good" : shopCount >= 3 ? "medium" : "limited",
      label: statusLabel(shopCount >= 10 ? "good" : shopCount >= 3 ? "medium" : "limited"),
      description: "Учитывается количество магазинов в радиусе 1 км.",
    },
    medical: {
      status: medicalCount >= 3 ? "good" : medicalCount >= 1 ? "medium" : "limited",
      label: statusLabel(medicalCount >= 3 ? "good" : medicalCount >= 1 ? "medium" : "limited"),
      description: "Учитываются больницы, клиники и аптеки в ближайшем окружении.",
    },
  };
}

export function LocationAnalyticsCard({ result }: Props) {
  const analytics = result.location_analytics ?? fallbackAnalytics(result.features_used ?? {});

  return (
    <article className="analyticsCard">
      <span className="sectionKicker">Аналитика локации</span>
      <h3>Интерпретация окружения объекта</h3>
      <div className="locationGrid">
        {Object.entries(labels).map(([key, title]) => {
          const item = analytics[key];
          return (
            <div className={`locationItem ${item?.status ?? "medium"}`} key={key}>
              <span>{title}</span>
              <strong>{item?.label ?? "Средняя доступность"}</strong>
              <p>{item?.description ?? "Система оценивает инфраструктурное окружение объекта."}</p>
            </div>
          );
        })}
      </div>
    </article>
  );
}
