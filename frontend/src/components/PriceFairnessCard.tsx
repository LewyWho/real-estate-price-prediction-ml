/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import type { PredictionResponse } from "../api";

type Props = {
  result: PredictionResponse;
};

const rub = new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 0 });

function statusClass(status?: string | null) {
  if (status === "overpriced") {
    return "statusOver";
  }
  if (status === "underpriced") {
    return "statusUnder";
  }
  if (status === "fair") {
    return "statusFair";
  }
  return "statusNeutral";
}

export function PriceFairnessCard({ result }: Props) {
  if (!result.listing_price_rub) {
    return (
      <article className="analyticsCard">
        <span className="sectionKicker">Оценка справедливости цены</span>
        <h3>Цена объявления не указана</h3>
        <p>
          Добавьте цену объявления в форме, чтобы система сравнила её с прогнозом модели и
          рассчитала отклонение от ориентировочной рыночной стоимости.
        </p>
      </article>
    );
  }

  return (
    <article className="analyticsCard">
      <div className="cardTitleRow">
        <div>
          <span className="sectionKicker">Оценка справедливости цены</span>
          <h3>{result.price_status_label ?? "Сравнение с рынком"}</h3>
        </div>
        <span className={`fairnessBadge ${statusClass(result.price_status)}`}>
          {result.price_status === "overpriced"
            ? "Завышение"
            : result.price_status === "underpriced"
              ? "Занижение"
              : "Близко к рынку"}
        </span>
      </div>

      <div className="fairnessGrid">
        <div>
          <span>Цена объявления</span>
          <strong>{rub.format(result.listing_price_rub)} ₽</strong>
        </div>
        <div>
          <span>Прогноз модели</span>
          <strong>{rub.format(result.price_rub)} ₽</strong>
        </div>
        <div>
          <span>Разница</span>
          <strong>{rub.format(result.difference_rub ?? 0)} ₽</strong>
        </div>
        <div>
          <span>Отклонение</span>
          <strong>{(result.difference_percent ?? 0).toFixed(2)}%</strong>
        </div>
      </div>
    </article>
  );
}
