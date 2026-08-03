from pydantic import BaseModel
from typing import Any, Optional, Dict

class ServiceResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "message": "Services fetched successfully",
                    "data": [
                        {
                            "id": "1",
                            "name": "Service 1",
                            "description": "Description 1"
                        }
                    ]
                }
            ]
        }
    }

class CreditScoreRequest(BaseModel):
    model_config = {
        "extra": "allow",
        "json_schema_extra": {
            "examples": [
                {
                    "mobile_number": "9876543210",
                    "pan_number": "ABCDE1234F"
                }
            ]
        }
    }
class BuyPlanRequest(BaseModel):
    model_config = {
        "extra": "allow",
        "json_schema_extra": {
            "examples": [
                {
                    "plan_id": "plan_123",
                    "payment_method": "upi"
                }
            ]
        }
    }

class GenerateLoanURLRequest(BaseModel):
    model_config = {
        "extra": "allow",
        "json_schema_extra": {
            "examples": [
                {
                    "amount": 50000,
                    "tenure": 12
                }
            ]
        }
    }

class PayInRequest(BaseModel):
    model_config = {
        "extra": "allow",
        "json_schema_extra": {
            "examples": [
                {
                    "amount": 1000,
                    "currency": "INR",
                    "payment_method": "upi"
                }
            ]
        }
    }
