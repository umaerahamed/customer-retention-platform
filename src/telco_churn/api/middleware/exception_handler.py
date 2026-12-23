import datetime
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from telco_churn.api.middleware.logging import err_logger, settings
from telco_churn.api.middleware.timing import request_id_contextvars
from telco_churn.api.schemas.errors import ErrorResponse


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    req_id = request_id_contextvars.get() or "unknown"
    details = exc.errors()

    err_logger.error(
        "Validation Error at %s %s: %s",
        request.method,
        request.url.path,
        str(details),
        extra={"request_id": req_id},
    )

    content = ErrorResponse(
        status="error",
        message="Request validation failed",
        details=details,
        timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        request_id=req_id,
    ).model_dump()

    return JSONResponse(status_code=422, content=content)


async def global_exception_handler(request: Request, exc: Exception):
    req_id = request_id_contextvars.get() or "unknown"

    err_logger.error(
        "Unhandled Exception at %s %s: %s",
        request.method,
        request.url.path,
        str(exc),
        exc_info=True,
        extra={"request_id": req_id},
    )

    detail_msg = (
        str(exc)
        if settings.api_env == "development"
        else "An unexpected error occurred."
    )
    content = ErrorResponse(
        status="error",
        message="Internal server error",
        details=detail_msg,
        timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        request_id=req_id,
    ).model_dump()

    return JSONResponse(status_code=500, content=content)
