/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import type { ExplanationResponse } from "../api";

type Props = {
  explanation?: ExplanationResponse;
};

const categoryLabels: Record<string, string> = {
  object: "Объект",
  building: "Дом",
  location: "Локация",
  infrastructure: "Инфраструктура",
  transport: "Транспорт",
};

function impactLabel(impact: string) {
  if (impact === "positive") {
    return "положительный";
  }
  if (impact === "negative") {
    return "требует внимания";
  }
  return "нейтральный";
}

function levelLabel(level: string) {
  if (level === "high") {
    return "высокий уровень";
  }
  if (level === "low") {
    return "низкий уровень";
  }
  return "средний уровень";
}

function riskLabel(type: string) {
  if (type === "warning") {
    return "предупреждение";
  }
  if (type === "success") {
    return "положительный сигнал";
  }
  return "информация";
}

export function ExplanationCard({ explanation }: Props) {
  if (!explanation) {
    return (
      <article className="analyticsCard">
        <span className="sectionKicker">Объяснение оценки</span>
        <h3>Объяснение недоступно</h3>
        <p className="mutedNote">Объяснение оценки недоступно для текущего расчёта.</p>
      </article>
    );
  }

  return (
    <article className="analyticsCard explanationCard">
      <span className="sectionKicker">Объяснение оценки</span>
      <h3>Аналитическая интерпретация результата</h3>
      <p className="explanationSummary">{explanation.summary}</p>

      <div className="explanationSection">
        <h4>Главные факторы</h4>
        <div className="explanationFactorGrid">
          {explanation.main_factors.map((factor) => (
            <div className={`explanationFactor ${factor.impact}`} key={`${factor.category}-${factor.name}`}>
              <div className="explanationFactorTop">
                <strong>{factor.name}</strong>
                <span>{categoryLabels[factor.category] ?? factor.category}</span>
              </div>
              <div className="explanationTags">
                <i>{impactLabel(factor.impact)}</i>
                <i>{levelLabel(factor.level)}</i>
              </div>
              <p>{factor.description}</p>
              <small>{factor.details}</small>
            </div>
          ))}
        </div>
      </div>

      <div className="explanationSection">
        <h4>Логика расчёта</h4>
        <div className="reasoningList">
          {explanation.price_reasoning.map((item) => (
            <div className="reasoningItem" key={item.title}>
              <strong>{item.title}</strong>
              <p>{item.text}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="explanationSection">
        <h4>Риски и особенности</h4>
        <div className="riskList">
          {explanation.risk_flags.map((flag) => (
            <div className={`riskItem ${flag.type}`} key={`${flag.type}-${flag.title}`}>
              <span>{riskLabel(flag.type)}</span>
              <strong>{flag.title}</strong>
              <p>{flag.text}</p>
            </div>
          ))}
        </div>
      </div>
    </article>
  );
}
