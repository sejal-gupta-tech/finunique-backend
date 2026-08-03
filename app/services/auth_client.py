import logging
from app.config import settings
from app.services.base_client import BaseClient

logger = logging.getLogger(__name__)

class AuthClient(BaseClient):
    def __init__(self):
        self.base_url = "deprecated"
    
    async def send_otp(self, mobile_number: str) -> dict:
        url = f"{self.base_url}/send-otp" 
        payload = {"mobileNumber": mobile_number}
        return await self.post(url, json=payload)
                
    async def verify_otp(self, mobile_number: str, otp: str) -> dict:
        url = f"{self.base_url}/verify-otp" 
        payload = {"mobileNumber": mobile_number, "otp": otp}
        return await self.post(url, json=payload)

auth_client = AuthClient()

# DEPRECATED: This client is deprecated. Please use otp_service.py and msg91_client.py instead.
# It will be removed in a future cleanup step after the new MSG91 implementation is verified.
