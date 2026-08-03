from pydantic import BaseModel, Field
from typing import Optional

class AadhaarValidationRequest(BaseModel):
    aadhaar_number: str = Field(..., min_length=12, max_length=12, pattern=r'^\d{12}$', description="Exactly 12 digits, numeric only")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "aadhaar_number": "123456789012"
                }
            ]
        }
    }

class GenerateAadhaarOTPRequest(BaseModel):
    id_number: str = Field(..., min_length=12, max_length=12, pattern=r'^\d{12}$', description="Exactly 12 digits, numeric only")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id_number": "123456789012"
                }
            ]
        }
    }

class VerifyAadhaarOTPRequest(BaseModel):
    request_id: str = Field(..., description="The request ID received during OTP generation")
    otp: str = Field(..., min_length=6, max_length=6, pattern=r'^\d{6}$', description="Exactly 6 digits, numeric only")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "request_id": "3987654",
                    "otp": "123456"
                }
            ]
        }
    }

class AadhaarValidationDataInner(BaseModel):
    status: Optional[str] = None
    state: Optional[str] = None
    age_range: Optional[str] = None
    gender: Optional[str] = None
    masked_mobile_number: Optional[str] = None
    aadhaar_status_code: Optional[str] = None
    aadhaar_number: Optional[str] = None

class AadhaarValidationData(BaseModel):
    data: Optional[AadhaarValidationDataInner] = None
    status_code: Optional[int] = None
    message: Optional[str] = None

class AadhaarValidationResponse(BaseModel):
    statuscode: Optional[str] = None
    status: Optional[bool] = None
    message: Optional[str] = None
    txnid: Optional[str] = None
    data: Optional[AadhaarValidationData] = None
    request_id: Optional[int] = None
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                  "statuscode": "TXN",
                  "status": True,
                  "message": "Aadhaar Verified Successfully",
                  "txnid": "TXNXXXXXXXXXXXX",
                  "data": {
                    "data": {
                      "status": "success_aadhaar",
                      "state": "Uttar Pradesh",
                      "age_range": "20-30",
                      "gender": "FEMALE",
                      "masked_mobile_number": "******6754",
                      "aadhaar_status_code": "1",
                      "aadhaar_number": "XXXXXXXX9012"
                    },
                    "status_code": 200,
                    "message": None
                  },
                  "request_id": 156676
                }
            ]
        }
    }

class GenerateAadhaarOTPResponse(BaseModel):
    statuscode: Optional[str] = None
    status: Optional[bool] = None
    message: Optional[str] = None
    request_id: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                  "statuscode": "TXN",
                  "status": True,
                  "message": "OTP sent successfully",
                  "request_id": "3987654"
                }
            ]
        }
    }

class AadhaarAddress(BaseModel):
    care_of: Optional[str] = None
    house: Optional[str] = None
    street: Optional[str] = None
    loc: Optional[str] = None
    vtc: Optional[str] = None
    po: Optional[str] = None
    subdist: Optional[str] = None
    dist: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

class AadhaarVerifyData(BaseModel):
    full_name: Optional[str] = None
    aadhaar_number: Optional[str] = None
    dob: Optional[str] = None
    gender: Optional[str] = None
    zip: Optional[str] = None
    status: Optional[str] = None
    address: Optional[AadhaarAddress] = None

class VerifyAadhaarOTPResponse(BaseModel):
    statuscode: Optional[str] = None
    status: Optional[bool] = None
    message: Optional[str] = None
    data: Optional[AadhaarVerifyData] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                  "statuscode": "TXN",
                  "status": True,
                  "message": "Aadhaar Verified Successfully",
                  "data": {
                    "full_name": "Test User",
                    "aadhaar_number": "XXXX-XXXX-9012",
                    "dob": "1998-01-01",
                    "gender": "M",
                    "zip": "110001",
                    "status": "success_aadhaar",
                    "address": {
                      "care_of": "S/O: Test Guardian",
                      "house": "123",
                      "street": "Test Street",
                      "loc": "Test Locality",
                      "vtc": "Test VTC",
                      "po": "Test Post Office",
                      "subdist": "Test Sub District",
                      "dist": "Test District",
                      "state": "Delhi",
                      "country": "India"
                    }
                  }
                }
            ]
        }
    }
