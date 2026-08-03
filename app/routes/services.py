from fastapi import APIRouter, Header, HTTPException
from typing import Optional
from app.services.services_client import services_client
from app.schemas.services import ServiceResponse, CreditScoreRequest, BuyPlanRequest, GenerateLoanURLRequest, PayInRequest
from app.core.response import success_response
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/service", tags=["Services"])
loan_router = APIRouter(prefix="/api/v1/loan", tags=["Services"])
payment_router = APIRouter(prefix="/api/v1/payment", tags=["Services"])

@router.get(
    "",
    response_model=ServiceResponse,
    summary="Get All Services",
    description="Fetch all available services from the external service provider."
)
async def get_services(
    authorization: Optional[str] = Header(None, description="Bearer token for authentication")
):
    logger.info("Incoming request: get_services")
    
    if not authorization:
        logger.warning("Missing Authorization header in request to get_services")
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    # We strip "Bearer " if present to normalize, or we can just pass the raw value
    # But since the client handles formatting, we can just pass it as is.
    # The client adds "Bearer " if it's missing.
    token = authorization.replace("Bearer ", "").strip() if authorization.startswith("Bearer ") else authorization
    
    logger.info("Outgoing request: calling services_client.get_all_services")
    response = await services_client.get_all_services(token)
    
    logger.info("Success: retrieved services")
    
    # The requirement says: "Return the external API response exactly as received. Do not modify the response."
    # However, since we are using `success_response` helper per requirements, we'll wrap it if it's not already wrapped,
    # or just return it directly if we must return it EXACTLY as received.
    # Wait, the user said "Return the external API response exactly as received. Do not modify the response." and "Reuse: response helper".
    # Since `success_response` wraps data in {"success": True, "message": ..., "data": ...},
    # returning it EXACTLY as received might mean returning the dict directly.
    # But to use the response helper, maybe `success_response(data=response)`?
    # Let's just return it directly since Fastapi will serialize the dict, or use success_response if it has message and data fields.
    # To strictly follow "Return the external API response exactly as received", returning `response` is safest.
    return response

@router.post(
    "/credit-score/check",
    response_model=ServiceResponse,
    summary="Check Credit Score",
    description="Proxies the external Credit Score API."
)
async def check_credit_score(
    request: CreditScoreRequest,
    authorization: Optional[str] = Header(None, description="Bearer token for authentication")
):
    logger.info("Incoming request: check_credit_score")
    
    if not authorization:
        logger.warning("Missing Authorization header in request to check_credit_score")
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    token = authorization.replace("Bearer ", "").strip() if authorization.startswith("Bearer ") else authorization
    
    logger.info("Outgoing request: calling services_client.check_credit_score")
    
    # Dump exactly as received
    payload = request.model_dump()
    
    response = await services_client.check_credit_score(token, payload)
    
    logger.info("Success: retrieved credit score")
    
    return response

@router.get(
    "/plans",
    response_model=ServiceResponse,
    summary="Get All Plans",
    description="Returns the list of all available service plans from the external API."
)
async def get_all_plans(
    authorization: Optional[str] = Header(None, description="Bearer token for authentication")
):
    logger.info("Incoming request: get_all_plans")
    
    if not authorization:
        logger.warning("Missing Authorization header in request to get_all_plans")
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    token = authorization.replace("Bearer ", "").strip() if authorization.startswith("Bearer ") else authorization
    
    logger.info("Outgoing request: calling services_client.get_all_plans")
    response = await services_client.get_all_plans(token)
    
    logger.info("Success: retrieved plans")
    return response

@router.post(
    "/plans/buyplan",
    response_model=ServiceResponse,
    summary="Buy Service Plan",
    description="Purchase a service plan from the external Finunique API."
)
async def buy_plan(
    request: BuyPlanRequest,
    authorization: Optional[str] = Header(None, description="Bearer token for authentication")
):
    logger.info("Incoming request: buy_plan")
    
    if not authorization:
        logger.warning("Missing Authorization header in request to buy_plan")
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    token = authorization.replace("Bearer ", "").strip() if authorization.startswith("Bearer ") else authorization
    
    logger.info("Outgoing request: calling services_client.buy_plan")
    
    # Dump exactly as received
    payload = request.model_dump()
    
    response = await services_client.buy_plan(token, payload)
    
    logger.info("Success: purchased plan")
    
    return response

@router.get(
    "/plans/history",
    response_model=ServiceResponse,
    summary="Get Plan Purchase History",
    description="Returns the authenticated user's purchased plan history from the external Finunique API."
)
async def get_plan_history(
    authorization: Optional[str] = Header(None, description="Bearer token for authentication")
):
    logger.info("Incoming request: get_plan_history")
    
    if not authorization:
        logger.warning("Missing Authorization header in request to get_plan_history")
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    token = authorization.replace("Bearer ", "").strip() if authorization.startswith("Bearer ") else authorization
    
    logger.info("Outgoing request: calling services_client.get_plan_history")
    response = await services_client.get_plan_history(token)
    
    logger.info("Success: retrieved plan history")
    
    return response

@loan_router.post(
    "/generate-url",
    response_model=ServiceResponse,
    summary="Generate Loan URL",
    description="Generate a loan application URL by proxying the external Finunique Loan Lead API."
)
async def generate_loan_url(
    request: GenerateLoanURLRequest,
    authorization: Optional[str] = Header(None, description="Bearer token for authentication")
):
    logger.info("Incoming request: generate_loan_url")
    
    if not authorization:
        logger.warning("Missing Authorization header in request to generate_loan_url")
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    token = authorization.replace("Bearer ", "").strip() if authorization.startswith("Bearer ") else authorization
    
    logger.info("Outgoing request: calling services_client.generate_loan_url")
    
    # Dump exactly as received
    payload = request.model_dump()
    
    response = await services_client.generate_loan_url(token, payload)
    
    logger.info("Success: generated loan url")
    
    return response

@payment_router.post(
    "/payin",
    response_model=ServiceResponse,
    summary="Pay In",
    description="Add money to the user's wallet by proxying the external Finunique Pay In API."
)
async def payin(
    request: PayInRequest,
    authorization: Optional[str] = Header(None, description="Bearer token for authentication")
):
    logger.info("Incoming request: payin")
    
    if not authorization:
        logger.warning("Missing Authorization header in request to payin")
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    token = authorization.replace("Bearer ", "").strip() if authorization.startswith("Bearer ") else authorization
    
    logger.info("Outgoing request: calling services_client.payin")
    
    # Dump exactly as received
    payload = request.model_dump()
    
    response = await services_client.payin(token, payload)
    
    logger.info("Success: processed payin")
    
    return response
