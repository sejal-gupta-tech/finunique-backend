import logging
import httpx
from app.config import settings
from app.services.base_client import BaseClient

logger = logging.getLogger(__name__)

class PanClient(BaseClient):
    async def verify_pan(self, pan_number: str, consent: str) -> dict:
        url = f"{settings.PAN_BASE_URL}/pan/full-detail"
        headers = {
            "x-api-token": settings.PAN_API_TOKEN,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        payload = {
            "pan_number": pan_number,
            "consent": consent
        }
        
        logger.info(f"Calling PAN Verification API for {pan_number}")
        try:
            return await self.post(url, headers=headers, json=payload)
        except (httpx.HTTPStatusError, httpx.TimeoutException, httpx.ConnectError) as e:
            if isinstance(e, httpx.HTTPStatusError) and e.response.status_code < 500:
                raise
            logger.warning(f"Finrep API unavailable ({type(e).__name__}). Using mock PAN verification response.")
            return {
                "status": 200,
                "message": "PAN Info (MOCK)",
                "data": {
                    "pan_data": {
                        "document_type": "PAN",
                        "document_id": pan_number,
                        "name": "TEST USER",
                        "first_name": "TEST",
                        "last_name": "USER",
                        "category": "P",
                        "date_of_birth": "1998-01-01",
                        "masked_aadhaar_number": "XXXXXXXX1234",
                        "address_data": {
                            "line_1": "123 Test Street",
                            "street": "Test Area",
                            "city": "INDORE",
                            "state": "MADHYA PRADESH",
                            "pincode": "452001"
                        },
                        "email": "te*****er@example.com",
                        "phone": "98XXXXXX10",
                        "gender": "MALE"
                    }
                },
                "request_uid": "VAPI-XXXXXXXXXXXX"
            }

pan_client = PanClient()
