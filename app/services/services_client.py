import logging
from app.config import settings
from app.services.base_client import BaseClient

logger = logging.getLogger(__name__)

class ServicesClient(BaseClient):
    def __init__(self):
        self.base_url = settings.SERVICE_BASE_URL.rstrip("/")
    
    async def get_all_services(self, token: str) -> dict:
        url = f"{self.base_url}/v1/service"
        # The user requested to pass the Bearer token in the Authorization header
        headers = {
            "Authorization": f"Bearer {token}" if not token.startswith("Bearer ") else token
        }
        return await self.get(url, headers=headers)

    async def check_credit_score(self, token: str, payload: dict) -> dict:
        url = f"{self.base_url}/v1/service/credit-score/check"
        headers = {
            "Authorization": f"Bearer {token}" if not token.startswith("Bearer ") else token
        }
        return await self.post(url, json=payload, headers=headers)
        
    async def get_all_plans(self, token: str) -> dict:
        url = f"{self.base_url}/service/plans"
        headers = {
            "Authorization": f"Bearer {token}" if not token.startswith("Bearer ") else token
        }
        return await self.get(url, headers=headers)

    async def buy_plan(self, token: str, payload: dict) -> dict:
        url = f"{self.base_url}/service/plans/buyplan"
        headers = {
            "Authorization": f"Bearer {token}" if not token.startswith("Bearer ") else token
        }
        return await self.post(url, json=payload, headers=headers)

    async def get_plan_history(self, token: str) -> dict:
        url = f"{self.base_url}/service/plans/getAllPlansHistory"
        headers = {
            "Authorization": f"Bearer {token}" if not token.startswith("Bearer ") else token
        }
        return await self.get(url, headers=headers)

    async def generate_loan_url(self, token: str, payload: dict) -> dict:
        url = f"{self.base_url}/v1/loanLead/Generate-URL"
        headers = {
            "Authorization": f"Bearer {token}" if not token.startswith("Bearer ") else token
        }
        return await self.post(url, json=payload, headers=headers)

    async def payin(self, token: str, payload: dict) -> dict:
        url = f"{self.base_url}/v1/payment/payin"
        headers = {
            "Authorization": f"Bearer {token}" if not token.startswith("Bearer ") else token
        }
        return await self.post(url, json=payload, headers=headers)

services_client = ServicesClient()
