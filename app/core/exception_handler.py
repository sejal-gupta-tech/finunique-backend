from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import httpx
import logging
from app.core.response import error_response

logger = logging.getLogger(__name__)

def setup_exception_handlers(app: FastAPI):
    
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        logger.warning(f"HTTPException: {exc.detail}")
        return error_response(message=str(exc.detail), status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(f"Validation error: {exc.errors()}")
        return error_response(message="Validation Error", status_code=422, error_code="VALIDATION_ERROR")

    @app.exception_handler(httpx.TimeoutException)
    async def httpx_timeout_handler(request: Request, exc: httpx.TimeoutException):
        logger.error(f"Timeout connecting to external service: {exc}")
        return error_response(message="External service timeout", status_code=504, error_code="GATEWAY_TIMEOUT")

    @app.exception_handler(httpx.ConnectError)
    async def httpx_connect_handler(request: Request, exc: httpx.ConnectError):
        logger.error(f"Connection error to external service: {exc}")
        return error_response(message="External service unavailable", status_code=502, error_code="BAD_GATEWAY")

    @app.exception_handler(httpx.HTTPStatusError)
    async def httpx_status_handler(request: Request, exc: httpx.HTTPStatusError):
        try:
            error_detail = exc.response.json()
            # Try to get a detailed 'error' string, fallback to 'message'
            external_msg = error_detail.get("error") or error_detail.get("message") or "External API Error"
            message = f"External API Error: {external_msg}"
        except Exception:
            message = exc.response.text or "External API Error"
            
        if exc.response.status_code < 500:
            logger.warning(f"Client error from external service: {message}")
            status_code = exc.response.status_code
        else:
            logger.error(f"Server error from external service: {message}")
            status_code = 502  # Bad Gateway
            
        return error_response(message=message, status_code=status_code, error_code="EXTERNAL_API_ERROR")

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled server error: {exc}", exc_info=True)
        return error_response(message="Internal Server Error", status_code=500, error_code="INTERNAL_ERROR")
