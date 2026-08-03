import httpx
import logging
from typing import Any, Dict, Optional
from app.core.http_client import HTTPClient

logger = logging.getLogger(__name__)

class BaseClient:
    async def _request(self, method: str, url: str, **kwargs) -> Any:
        client = HTTPClient.get_client()
        logger.info(f"Outgoing request: {method} {url}")
        
        try:
            response = await client.request(method, url, **kwargs)
            response.raise_for_status()
            logger.info(f"Success response from: {method} {url}")
            return response.json()
        except httpx.TimeoutException as e:
            logger.error(f"Timeout Error in {self.__class__.__name__}: {e}")
            raise
        except httpx.ConnectError as e:
            logger.error(f"Connection Error in {self.__class__.__name__}: {e}")
            raise
        except httpx.HTTPStatusError as e:
            if e.response.status_code < 500:
                logger.warning(f"HTTP Client Error in {self.__class__.__name__}: {e}")
            else:
                logger.error(f"HTTP Server Error in {self.__class__.__name__}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected Exception in {self.__class__.__name__}: {e}")
            raise

    async def get(self, url: str, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None, **kwargs) -> Any:
        return await self._request("GET", url, params=params, headers=headers, **kwargs)

    async def post(self, url: str, json: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None, **kwargs) -> Any:
        return await self._request("POST", url, json=json, headers=headers, **kwargs)

    async def put(self, url: str, json: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None, **kwargs) -> Any:
        return await self._request("PUT", url, json=json, headers=headers, **kwargs)

    async def delete(self, url: str, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None, **kwargs) -> Any:
        return await self._request("DELETE", url, params=params, headers=headers, **kwargs)
