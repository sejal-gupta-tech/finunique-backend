from decimal import Decimal
from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db

from app.schemas.wallet import (
    WalletCreateResponse,
    WalletBalanceResponse,
    AddMoneyRequest,
    WithdrawRequest,
    WithdrawResponse,
    HistoryResponse,
    StatementResponse,
    TransferRequest,
    TransferResponse,
    LimitsResponse,
    BlockWalletRequest,
    BlockWalletResponse,
    UnblockWalletRequest,
    UnblockWalletResponse,
    TransactionResponse
)

from app.services.wallet_service import (
    create_wallet,
    get_wallet,
    add_money,
    withdraw_money,
    get_wallet_history,
    get_wallet_statement,
    transfer_money,
    get_wallet_limits,
    block_wallet,
    unblock_wallet,
    get_transaction_by_id
)

router = APIRouter(
    prefix="/wallet",
    tags=["Wallet"]
)

# Temporary user ID
TEMP_USER_ID = 1

@router.post(
    "/create",
    response_model=WalletCreateResponse
)
def create_user_wallet(
    db: Session = Depends(get_db)
):
    wallet = create_wallet(
        db=db,
        user_id=TEMP_USER_ID
    )
    return wallet

@router.get(
    "/balance",
    response_model=WalletBalanceResponse
)
def wallet_balance(
    db: Session = Depends(get_db)
):
    wallet = get_wallet(
        db=db,
        user_id=TEMP_USER_ID
    )
    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found"
        )
    return wallet

@router.post("/add-money")
def add_wallet_money(
    request: AddMoneyRequest,
    db: Session = Depends(get_db)
):
    try:
        wallet, transaction = add_money(
            db=db,
            user_id=TEMP_USER_ID,
            amount=request.amount,
            payment_method=request.payment_method
        )
        return {
            "status": "SUCCESS",
            "message": "Money added successfully",
            "wallet_balance": wallet.balance,
            "transaction_id": transaction.transaction_id
        }
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@router.post(
    "/withdraw",
    response_model=WithdrawResponse
)
def withdraw_wallet_money(
    request: WithdrawRequest,
    db: Session = Depends(get_db)
):
    try:
        wallet, transaction = withdraw_money(
            db=db,
            user_id=TEMP_USER_ID,
            amount=request.amount,
            withdraw_method=request.withdraw_method
        )
        return {
            "transaction_id": transaction.transaction_id,
            "status": "SUCCESS",
            "message": "Withdrawal successful",
            "amount": request.amount,
            "remaining_balance": wallet.balance
        }
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@router.get(
    "/history",
    response_model=HistoryResponse
)
def wallet_history(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    try:
        transactions, total_count = get_wallet_history(
            db=db,
            user_id=TEMP_USER_ID,
            limit=limit,
            offset=offset
        )
        return {
            "transactions": transactions,
            "total_count": total_count
        }
    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

def parse_custom_date(date_str: Optional[str]) -> Optional[datetime]:
    if not date_str:
        return None
    date_str = date_str.strip()
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    except Exception:
        pass

    formats = [
        "%d-%m-%Y",
        "%Y-%m-%d",
        "%d-%m-%YT%H:%M:%S.%fZ",
        "%d-%m-%YT%H:%M:%SZ",
        "%d-%m-%YT%H:%M:%S",
        "%d/%m/%Y",
        "%Y/%m/%d"
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            pass

    raise ValueError(f"Invalid date format: {date_str}. Use YYYY-MM-DD, DD-MM-YYYY, or ISO 8601 format.")


@router.get(
    "/statement",
    response_model=StatementResponse
)
def wallet_statement(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    try:
        parsed_start = parse_custom_date(start_date)
        parsed_end = parse_custom_date(end_date)
        
        return get_wallet_statement(
            db=db,
            user_id=TEMP_USER_ID,
            start_date=parsed_start,
            end_date=parsed_end
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@router.post(
    "/transfer",
    response_model=TransferResponse
)
def wallet_transfer(
    request: TransferRequest,
    db: Session = Depends(get_db)
):
    try:
        sender_wallet, transaction = transfer_money(
            db=db,
            sender_id=TEMP_USER_ID,
            receiver_wallet_number=request.receiver_wallet_number,
            amount=request.amount,
            description=request.description
        )
        return {
            "transaction_id": transaction.transaction_id,
            "status": "SUCCESS",
            "message": "Transfer successful",
            "amount": request.amount,
            "remaining_balance": sender_wallet.balance
        }
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@router.get(
    "/limits",
    response_model=LimitsResponse
)
def wallet_limits():
    return get_wallet_limits()

@router.post(
    "/block",
    response_model=BlockWalletResponse
)
def block_user_wallet(
    request: BlockWalletRequest,
    db: Session = Depends(get_db)
):
    try:
        wallet = block_wallet(
            db=db,
            user_id=TEMP_USER_ID,
            reason=request.reason
        )
        return {
            "wallet_id": wallet.id,
            "status": wallet.status,
            "message": "Wallet blocked successfully"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@router.post(
    "/unblock",
    response_model=UnblockWalletResponse
)
def unblock_user_wallet(
    request: UnblockWalletRequest,
    db: Session = Depends(get_db)
):
    try:
        wallet = unblock_wallet(
            db=db,
            user_id=TEMP_USER_ID,
            reason=request.reason
        )
        return {
            "wallet_id": wallet.id,
            "status": wallet.status,
            "message": "Wallet unblocked successfully"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@router.get(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse
)
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    try:
        return get_transaction_by_id(
            db=db,
            user_id=TEMP_USER_ID,
            transaction_id=transaction_id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
