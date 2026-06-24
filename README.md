# Система прогнозирования стоимости недвижимости

Проект содержит серверную часть на FastAPI, клиентскую часть на React/Vite, обученную модель машинного обучения ExtraTreesRegressor и данные инфраструктурных объектов Нижнего Новгорода для расчета геопространственных признаков.

## Структура

- `backend/` - исходный код серверного приложения.
- `frontend/` - исходный код клиентского веб-приложения.
- `model/` - обученная модель и перечень входных признаков.
- `data/` - данные инфраструктурных объектов.
- `docs/` - исходные справочные материалы проекта.
- `requirements.txt` - Python-зависимости backend.
- `APPENDIX_PROJECT_STRUCTURE.md` - описание структуры проекта для приложения к ВКР.

## Запуск backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r ..\requirements.txt
uvicorn app.main:app --reload
```

По умолчанию API доступен по адресу `http://127.0.0.1:8000`.

## Запуск frontend

```bash
cd frontend
npm install
npm run dev
```

По умолчанию клиентское приложение доступно по адресу `http://localhost:5173`.

При необходимости адрес backend задается в `frontend/.env.example` через переменную `VITE_API_URL`.
