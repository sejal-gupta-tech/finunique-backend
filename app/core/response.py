from fastapi.responses import JSONResponse
from typing import Any, Optional

def success_response(message: str, data: Optional[Any] = None) -> JSONResponse:
    content = {
        "success": True,
        "message": message,
    }
    if data is not None:
        content["data"] = data
    return JSONResponse(status_code=200, content=content)

def error_response(message: str, status_code: int = 400, error_code: Optional[str] = None) -> JSONResponse:
    content = {
        "success": False,
        "message": message,
    }
    if error_code:
        content["error_code"] = error_code
    return JSONResponse(status_code=status_code, content=content)
