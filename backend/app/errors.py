import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


logger = logging.getLogger("real_estate_analytics_api")


class PredictionRuntimeError(RuntimeError):
    pass


class DataSourceError(RuntimeError):
    pass


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(PredictionRuntimeError)
    async def prediction_error_handler(_: Request, exc: PredictionRuntimeError):
        logger.exception("Prediction failed: %s", exc)
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Не удалось выполнить прогноз. Проверьте корректность входных данных или повторите запрос позже."
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_: Request, exc: RequestValidationError):
        logger.info("Validation error: %s", exc)
        return JSONResponse(
            status_code=422,
            content={"detail": "Проверьте значения параметров объекта и повторите запрос."},
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(_: Request, exc: Exception):
        logger.exception("Unexpected API error: %s", exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Внутренняя ошибка сервера. Повторите запрос позже."},
        )
