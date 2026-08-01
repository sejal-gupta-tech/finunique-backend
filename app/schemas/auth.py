from pydantic import BaseModel, Field

class SendOTPRequest(BaseModel):
    mobileNumber: str = Field(..., pattern=r"^\d{10}$", description="Mobile number containing exactly 10 digits")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "mobileNumber": "9876543210"
            }
        }
    }

class VerifyOTPRequest(BaseModel):
    mobileNumber: str = Field(..., pattern=r"^\d{10}$", description="Mobile number containing exactly 10 digits")
    otp: str = Field(..., pattern=r"^\d{6}$", description="OTP containing exactly 6 digits")

    model_config = {
        "json_schema_extra": {
            "example": {
                "mobileNumber": "9876543210",
                "otp": "123456"
            }
        }
    }

class SuccessResponseModel(BaseModel):
    success: bool = True
    message: str
    data: dict = None

class ErrorResponseModel(BaseModel):
    success: bool = False
    message: str
    error_code: str = None
