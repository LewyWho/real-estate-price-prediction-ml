/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import type { PredictionPayload, PredictionResponse } from "../api";
import { AnalogsCard } from "./AnalogsCard";
import { ExplanationCard } from "./ExplanationCard";
import { FeatureInfluenceCard } from "./FeatureInfluenceCard";
import { InfrastructureCard } from "./InfrastructureCard";
import { LocationAnalyticsCard } from "./LocationAnalyticsCard";
import { PriceFairnessCard } from "./PriceFairnessCard";

type Props = {
  form: PredictionPayload;
  result: PredictionResponse | null;
};

const rub = new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 0 });

export function ResultDashboard({ form, result }: Props) {
  if (!result) {
    return (
      <section className="dashboardEmpty panel">
        <span className="sectionKicker">Аналитический dashboard</span>
        <h2>Результат появится после расчёта</h2>
        <p>
          Система подготовит прогноз рыночной стоимости, оценку справедливости цены,
          инфраструктурный профиль, факторы оценки и структуру блока аналогов.
        </p>
      </section>
    );
  }

  return (
    <section className="resultDashboard" aria-label="Результаты аналитической оценки">
      <article className="panel priceHeroCard">
        <span className="sectionKicker">Прогноз стоимости</span>
        <h2>Ориентировочная рыночная стоимость</h2>
        <strong>{rub.format(result.price_rub)} ₽</strong>
        <p>{result.price_mln_rub.toFixed(2)} млн ₽</p>
        <small>
          Прогноз является ориентировочной оценкой модели машинного обучения и не является
          официальным экспертным заключением.
        </small>
      </article>

      <PriceFairnessCard result={result} />
      <ExplanationCard explanation={result.explanation} />
      <LocationAnalyticsCard result={result} />
      <InfrastructureCard result={result} />
      <FeatureInfluenceCard form={form} result={result} />
      <AnalogsCard result={result} />
    </section>
  );
}
