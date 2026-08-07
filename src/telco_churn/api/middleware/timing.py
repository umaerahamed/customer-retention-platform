import time
import uuid
import contextvars
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from telco_churn.api.middleware.logging import api_logger

request_id_contextvars = contextvars.ContextVar("request_id", default="")

class TimingAndRequestIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        from telco_churn.api.metrics_registry import REQUEST_COUNT, REQUEST_LATENCY
        
        start_time = time.time()
        
        req_id = str(uuid.uuid4())
        request_id_contextvars.set(req_id)
        
        request.state.request_id = req_id
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        response.headers["X-Request-ID"] = req_id
        
        # Update prometheus metrics
        route_path = request.url.path
        REQUEST_COUNT.labels(method=request.method, endpoint=route_path, status_code=response.status_code).inc()
        REQUEST_LATENCY.labels(method=request.method, endpoint=route_path).observe(process_time)
        
        api_logger.info(
            "Request %s %s completed in %.4fs",
            request.method, request.url.path, process_time,
            extra={"request_id": req_id}
        )
        
        return response
