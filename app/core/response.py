from fastapi.responses import JSONResponse
from typing import Any, Optional

def success_response(message: str, data: Optional[Any] = None, **kwargs) -> JSONResponse:
    content = {
        "success": True,
        "message": message,
    }
    if data is not None:
        content["data"] = data
    content.update(kwargs)
    return JSONResponse(status_code=200, content=content)

def error_response(message: str, status_code: int = 400, error_code: Optional[str] = None, **kwargs) -> JSONResponse:
    content = {
        "success": False,
        "message": message,
    }
    if error_code:
        content["error_code"] = error_code
    content.update(kwargs)
    return JSONResponse(status_code=status_code, content=content)
