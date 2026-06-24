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

export function AnalogsCard({ result }: Props) {
  const analogs = result.analogs ?? [];

  if (analogs.length === 0) {
    return null;
  }

  return (
    <article className="analyticsCard">
      <span className="sectionKicker">Подбор аналогов</span>
      <h3>Сопоставимые объекты для аргументации цены</h3>
      {result.analogs_status && <p className="mutedNote">{result.analogs_status}</p>}

      <div className="analogGrid">
        {analogs.slice(0, 5).map((analog, index) => (
          <div className="analogItem" key={`${analog.lat}-${analog.lon}-${index}`}>
            <div className="analogTopline">
              <strong>{analog.address ?? `Аналог ${index + 1}`}</strong>
              <span>{analog.source === "model_generated" ? "модельный срез" : "база объявлений"}</span>
            </div>
            <b>{analog.price_rub ? `${rub.format(analog.price_rub)} ₽` : "Цена не указана"}</b>
            <dl>
              <div>
                <dt>Площадь</dt>
                <dd>{analog.total_area_m2 ?? "—"} м2</dd>
              </div>
              <div>
                <dt>Комнаты</dt>
                <dd>{analog.rooms ?? "—"}</dd>
              </div>
              <div>
                <dt>Этаж</dt>
                <dd>
                  {analog.floor ?? "—"}
                  {analog.floors_total ? ` / ${analog.floors_total}` : ""}
                </dd>
              </div>
              <div>
                <dt>Удалённость</dt>
                <dd>{analog.distance_km ?? "—"} км</dd>
              </div>
            </dl>
          </div>
        ))}
      </div>
    </article>
  );
}
