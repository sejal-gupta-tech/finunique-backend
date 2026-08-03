from pydantic import BaseModel, Field
from typing import Optional

class PanVerificationRequest(BaseModel):
    pan_number: str = Field(..., pattern=r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', description="Standard Indian PAN format")
    consent: str = Field(default="Y", pattern=r'^[YN]$', description="User consent for PAN verification (Y or N)")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "pan_number": "ABCDE1234F",
                    "consent": "Y"
                }
            ]
        }
    }

class AddressData(BaseModel):
    line_1: Optional[str] = None
    street: Optional[str] = None
    city: Optional[str] = None
    line_5: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None

class PanData(BaseModel):
    document_type: Optional[str] = None
    document_id: Optional[str] = None
    name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    category: Optional[str] = None
    date_of_birth: Optional[str] = None
    masked_aadhaar_number: Optional[str] = None
    address_data: Optional[AddressData] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[str] = None

class PanResponseData(BaseModel):
    pan_data: Optional[PanData] = None

class PanVerificationResponse(BaseModel):
    status: int
    message: str
    data: Optional[PanResponseData] = None
    request_uid: Optional[str] = None
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": 200,
                    "message": "PAN Info",
                    "data": {
                        "pan_data": {
                            "document_type": "PAN",
                            "document_id": "ABCDE1234F",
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
                                "line_5": "Indore G.P.O.",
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
            ]
        }
    }
