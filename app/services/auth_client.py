import httpx
import logging
from app.config import settings
from app.core.http_client import HTTPClient

logger = logging.getLogger(__name__)

class AuthClient:
    def __init__(self):
        self.base_url = settings.AUTH_SERVICE_BASE_URL.rstrip("/")
    
    async def send_otp(self, mobile_number: str) -> dict:
        url = f"{self.base_url}/send-otp" 
        payload = {"mobileNumber": mobile_number}
        client = HTTPClient.get_client()
        
        try:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException as e:
            logger.error(f"Timeout Error in auth_client: {e}")
            raise
        except httpx.ConnectError as e:
            logger.error(f"Connection Error in auth_client: {e}")
            raise
        except httpx.HTTPStatusError as e:
            if e.response.status_code < 500:
                logger.warning(f"HTTP Client Error in auth_client: {e}")
            else:
                logger.error(f"HTTP Server Error in auth_client: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected Exception in auth_client: {e}")
            raise
                
    async def verify_otp(self, mobile_number: str, otp: str) -> dict:
        url = f"{self.base_url}/verify-otp" 
        payload = {"mobileNumber": mobile_number, "otp": otp}
        client = HTTPClient.get_client()
        
        try:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException as e:
            logger.error(f"Timeout Error in auth_client: {e}")
            raise
        except httpx.ConnectError as e:
            logger.error(f"Connection Error in auth_client: {e}")
            raise
        except httpx.HTTPStatusError as e:
            if e.response.status_code < 500:
                logger.warning(f"HTTP Client Error in auth_client: {e}")
            else:
                logger.error(f"HTTP Server Error in auth_client: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected Exception in auth_client: {e}")
            raise

auth_client = AuthClient()
