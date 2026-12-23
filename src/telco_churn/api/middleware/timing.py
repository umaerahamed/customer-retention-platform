import time
import uuid
import contextvars
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from telco_churn.api.middleware.logging import api_logger

request_id_contextvars = contextvars.ContextVar("request_id", default="")


class TimingAndRequestIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()

        req_id = str(uuid.uuid4())
        token = request_id_contextvars.set(req_id)
        request.state.request_id = req_id

        try:
            response = await call_next(request)
        finally:
            request_id_contextvars.reset(token)

        process_time = time.perf_counter() - start_time
        response.headers["X-Process-Time"] = f"{process_time:.6f}"
        response.headers["X-Request-ID"] = req_id

        api_logger.info(
            "Request %s %s completed in %.4fs",
            request.method,
            request.url.path,
            process_time,
            extra={"request_id": req_id},
        )
        return response
