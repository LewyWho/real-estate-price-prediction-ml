/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

const steps = [
  {
    title: "Ввод параметров объекта",
    text: "Аналитик указывает характеристики квартиры и, при необходимости, цену объявления.",
  },
  {
    title: "Выбор точки на карте",
    text: "Координаты объекта фиксируют пространственное положение внутри Нижегородской области.",
  },
  {
    title: "Расчёт геопризнаков",
    text: "Backend рассчитывает инфраструктурное окружение и дополнительные признаки для модели.",
  },
  {
    title: "Прогноз и интерпретация",
    text: "ML-модель возвращает стоимость, а интерфейс показывает аналитические выводы для принятия решений.",
  },
];

export function HowItWorks() {
  return (
    <section className="howSection" aria-label="Как работает система">
      <div className="sectionHeader">
        <div>
          <span className="sectionKicker">Методика</span>
          <h2>Как работает система</h2>
        </div>
      </div>

      <div className="stepsGrid">
        {steps.map((step, index) => (
          <article className="stepCard" key={step.title}>
            <span>{String(index + 1).padStart(2, "0")}</span>
            <h3>{step.title}</h3>
            <p>{step.text}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
