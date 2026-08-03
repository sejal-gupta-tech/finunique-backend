import logging
from app.services.base_client import BaseClient
from app.config import settings

logger = logging.getLogger(__name__)

class Msg91Client(BaseClient):
    def __init__(self):
        # We use the generic flow API as it handles custom variables (like OTP) for specific templates.
        self.base_url = "https://control.msg91.com/api/v5"
    
    async def send_otp(self, mobile_number: str, otp: str, template_id: str) -> dict:
        """
        Sends an OTP using MSG91 Flow API.
        """
        url = f"{self.base_url}/flow/"
        
        # Ensure mobile number has country code (defaulting to 91 for India if exactly 10 digits)
        if len(mobile_number) == 10 and mobile_number.isdigit():
            mobile_number = f"91{mobile_number}"
            
        payload = {
            "template_id": template_id,
            "short_url": "0",
            "recipients": [
                {
                    "mobiles": mobile_number,
                    "otp": otp
                }
            ]
        }
        
        headers = {
            "authkey": settings.MSG91_AUTH_KEY,
            "accept": "application/json",
            "content-type": "application/json"
        }
        
        logger.info(f"Sending MSG91 Flow request to {mobile_number}")
        return await self.post(url, json=payload, headers=headers)

msg91_client = Msg91Client()
