/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import type { Dispatch, SetStateAction } from "react";
import type { PredictionPayload } from "../api";

type Props = {
  error: string;
  form: PredictionPayload;
  loading: boolean;
  setForm: Dispatch<SetStateAction<PredictionPayload>>;
  onSubmit: () => void;
};

const objectTypes = [
  { value: 1, label: "Квартира" },
  { value: 2, label: "Апартаменты" },
];

const buildingTypes = [
  { value: 0, label: "Не указан" },
  { value: 1, label: "Панельный" },
  { value: 2, label: "Кирпичный" },
  { value: 3, label: "Монолитный" },
  { value: 4, label: "Блочный" },
];

export function PredictionForm({ error, form, loading, setForm, onSubmit }: Props) {
  function updateField(name: keyof PredictionPayload, value: number | undefined) {
    setForm((prev) => ({
      ...prev,
      [name]: value,
    }));
  }

  return (
    <section className="panel formPanel" aria-label="Параметры объекта">
      <div className="sectionHeader compact">
        <div>
          <span className="sectionKicker">Профессиональная оценка объекта</span>
          <h2>Параметры недвижимости</h2>
        </div>
      </div>

      <div className="formGrid">
        <label className="field">
          <span>Количество комнат</span>
          <input
            type="number"
            value={form.rooms}
            min={0}
            max={10}
            onChange={(event) => updateField("rooms", Number(event.target.value))}
          />
        </label>

        <label className="field">
          <span>Общая площадь, м2</span>
          <input
            type="number"
            value={form.total_area_m2}
            min={5}
            max={300}
            step={0.1}
            onChange={(event) => updateField("total_area_m2", Number(event.target.value))}
          />
        </label>

        <label className="field">
          <span>Площадь кухни, м2</span>
          <input
            type="number"
            value={form.kitchen_area_m2}
            min={0}
            max={100}
            step={0.1}
            onChange={(event) => updateField("kitchen_area_m2", Number(event.target.value))}
          />
        </label>

        <div className="twoCols">
          <label className="field">
            <span>Этаж</span>
            <input
              type="number"
              value={form.floor}
              min={1}
              max={100}
              onChange={(event) => updateField("floor", Number(event.target.value))}
            />
          </label>

          <label className="field">
            <span>Этажность дома</span>
            <input
              type="number"
              value={form.floors_total}
              min={1}
              max={100}
              onChange={(event) => updateField("floors_total", Number(event.target.value))}
            />
          </label>
        </div>

        <label className="field">
          <span>Тип объекта</span>
          <select
            value={form.object_type}
            onChange={(event) => updateField("object_type", Number(event.target.value))}
          >
            {objectTypes.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span>Тип дома</span>
          <select
            value={form.building_type}
            onChange={(event) => updateField("building_type", Number(event.target.value))}
          >
            {buildingTypes.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span>Цена объявления, ₽</span>
          <input
            type="number"
            value={form.listing_price_rub ?? ""}
            min={1}
            step={10000}
            placeholder="Необязательно"
            onChange={(event) =>
              updateField(
                "listing_price_rub",
                event.target.value === "" ? undefined : Number(event.target.value),
              )
            }
          />
        </label>
      </div>

      <div className="coordsBox">
        <span>Широта: {form.lat.toFixed(6)}</span>
        <span>Долгота: {form.lon.toFixed(6)}</span>
      </div>

      {error && <div className="errorBox">{error}</div>}

      <button className="primaryButton" type="button" onClick={onSubmit} disabled={loading}>
        {loading ? "Аналитический расчёт..." : "Выполнить оценку объекта"}
      </button>
    </section>
  );
}
