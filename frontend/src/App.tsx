/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import { useState } from "react";
import { predictPrice, type PredictionPayload, type PredictionResponse } from "./api";
import { Footer } from "./components/Footer";
import { Hero } from "./components/Hero";
import { HowItWorks } from "./components/HowItWorks";
import { NnMap } from "./components/NnMap";
import { PredictionForm } from "./components/PredictionForm";
import { ResultDashboard } from "./components/ResultDashboard";
import { RoleCards } from "./components/RoleCards";
import "./styles.css";

const initialForm: PredictionPayload = {
  rooms: 1,
  total_area_m2: 35,
  kitchen_area_m2: 9,
  floor: 8,
  floors_total: 10,
  lat: 56.2965,
  lon: 43.9361,
  object_type: 1,
  building_type: 2,
};

function validateForm(form: PredictionPayload) {
  if (form.rooms < 0 || form.rooms > 10) {
    return "Количество комнат должно быть от 0 до 10.";
  }

  if (form.total_area_m2 < 5 || form.total_area_m2 > 300) {
    return "Общая площадь должна быть от 5 до 300 м2.";
  }

  if (form.kitchen_area_m2 < 0 || form.kitchen_area_m2 > 100) {
    return "Площадь кухни должна быть от 0 до 100 м2.";
  }

  if (form.floor < 1) {
    return "Этаж должен быть не меньше 1.";
  }

  if (form.floors_total < 1) {
    return "Этажность дома должна быть не меньше 1.";
  }

  if (form.floor > form.floors_total) {
    return "Этаж квартиры не может быть выше этажности дома.";
  }

  if (form.lat < 54 || form.lat > 59 || form.lon < 41 || form.lon > 49) {
    return "Выберите точку в пределах Нижегородской области.";
  }

  if (form.listing_price_rub !== undefined && form.listing_price_rub <= 0) {
    return "Цена объявления должна быть больше 0 или оставьте поле пустым.";
  }

  return "";
}

export default function App() {
  const [form, setForm] = useState<PredictionPayload>(initialForm);
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light">("dark");

  function updateCoords(lat: number, lon: number) {
    setForm((prev) => ({
      ...prev,
      lat,
      lon,
    }));
    setError("");
  }

  async function handlePredict() {
    const validationError = validateForm(form);

    if (validationError) {
      setError(validationError);
      return;
    }

    setLoading(true);
    setError("");

    try {
      const data = await predictPrice(form);
      setResult(data);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Не удалось выполнить аналитическую оценку. Повторите запрос позже.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className={`page ${theme === "light" ? "themeLight" : "themeDark"}`}>
      <div className="themeSwitcher" aria-label="Переключение темы">
        <button
          className={theme === "dark" ? "active" : ""}
          type="button"
          onClick={() => setTheme("dark")}
          aria-pressed={theme === "dark"}
        >
          Тёмная
        </button>
        <button
          className={theme === "light" ? "active" : ""}
          type="button"
          onClick={() => setTheme("light")}
          aria-pressed={theme === "light"}
        >
          Светлая
        </button>
      </div>

      <Hero />
      <RoleCards />

      <section className="workspace" aria-label="Рабочая область аналитической оценки">
        <div className="workspaceColumn">
          <PredictionForm
            error={error}
            form={form}
            loading={loading}
            setForm={setForm}
            onSubmit={handlePredict}
          />
        </div>

        <div className="workspaceColumn">
          <section className="panel mapPanel" aria-label="Карта выбора объекта">
            <div className="sectionHeader">
              <div>
                <span className="sectionKicker">Геоаналитика</span>
                <h2>Расположение объекта</h2>
              </div>
              <span className="statusDot">Радиус 1 км</span>
            </div>

            <NnMap lat={form.lat} lon={form.lon} onChange={updateCoords} />
          </section>

          <ResultDashboard form={form} result={result} />
        </div>
      </section>

      <HowItWorks />
      <Footer />
    </main>
  );
}
