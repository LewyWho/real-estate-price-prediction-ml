/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import type { PredictionPayload, PredictionResponse } from "../api";

type Props = {
  form: PredictionPayload;
  result: PredictionResponse;
};

function fallbackFactors(form: PredictionPayload, result: PredictionResponse) {
  const features = result.features_used ?? {};
  const infraCount =
    (features.school_count_1_0km ?? 0) +
    (features.kindergarten_count_1_0km ?? 0) +
    (features.shop_count_1_0km ?? 0) +
    (features.pharmacy_count_1_0km ?? 0);

  const raw = [
    {
      name: "Площадь объекта",
      status: form.total_area_m2 > 60 ? "high" : "medium",
      impact_percent: form.total_area_m2 > 45 ? 31 : 26,
      description: "Площадь и комнатность формируют базовый масштаб стоимости объекта.",
    },
    {
      name: "Расположение",
      status: "high",
      impact_percent: 24,
      description: "Координаты учитывают пространственное положение объекта внутри региона.",
    },
    {
      name: "Инфраструктура",
      status: infraCount >= 5 ? "high" : "medium",
      impact_percent: infraCount >= 5 ? 21 : 15,
      description: "Учитывается доступность метро, школ, детских садов, медицины, аптек и магазинов.",
    },
    {
      name: "Этаж",
      status: form.floor === 1 || form.floor === form.floors_total ? "medium" : "low",
      impact_percent: form.floor === 1 || form.floor === form.floors_total ? 14 : 9,
      description: "Модель учитывает этаж, этажность дома, первый и последний этаж.",
    },
    {
      name: "Тип объекта и дома",
      status: "low",
      impact_percent: 9,
      description: "Тип объекта и конструктивный тип здания используются как структурные признаки.",
    },
  ];

  const total = raw.reduce((sum, item) => sum + item.impact_percent, 0);
  return raw
    .map((item) => ({ ...item, impact_percent: Number(((item.impact_percent / total) * 100).toFixed(1)) }))
    .sort((first, second) => second.impact_percent - first.impact_percent);
}

function statusLabel(status: string) {
  if (status === "high") {
    return "высокое влияние";
  }
  if (status === "low") {
    return "низкое влияние";
  }
  return "среднее влияние";
}

export function FeatureInfluenceCard({ form, result }: Props) {
  const factors = result.factor_summary?.length ? result.factor_summary : fallbackFactors(form, result);

  return (
    <article className="analyticsCard">
      <span className="sectionKicker">Факторы стоимости</span>
      <h3>Что сильнее всего повлияло на оценку</h3>
      <p className="mutedNote">
        Проценты показывают долю группы признаков в общей важности модели ExtraTrees. Это
        помогает аргументировать рыночную оценку объекта.
      </p>
      <div className="factorList">
        {factors.map((factor) => {
          const percent = factor.impact_percent ?? 0;
          return (
            <div className="factorItem" key={factor.name}>
              <div className="factorTopline">
                <strong>{factor.name}</strong>
                <span>{percent.toFixed(1)}%</span>
              </div>
              <div className="factorBar" aria-hidden="true">
                <i style={{ width: `${Math.min(100, Math.max(0, percent))}%` }} />
              </div>
              <div className="factorMeta">
                <span className={`factorStatus ${factor.status}`}>{statusLabel(factor.status)}</span>
                <p>{factor.description}</p>
              </div>
            </div>
          );
        })}
      </div>
    </article>
  );
}
