from decimal import Decimal
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class WalletCreateResponse(BaseModel):
    wallet_id: int = Field(validation_alias="id")
    wallet_number: str
    balance: Decimal
    currency: str
    status: str

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class WalletBalanceResponse(BaseModel):
    wallet_id: int = Field(validation_alias="id")
    wallet_number: str
    balance: Decimal
    currency: str
    status: str

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class AddMoneyRequest(BaseModel):
    amount: Decimal = Field(
        ...,
        gt=0,
        description="Amount to add to wallet"
    )

    payment_method: str = Field(
        ...,
        min_length=2,
        max_length=30
    )


class WithdrawRequest(BaseModel):
    amount: Decimal = Field(
        ...,
        gt=0,
        description="Amount to withdraw"
    )

    withdraw_method: str = Field(
        ...,
        min_length=2,
        max_length=30
    )


class WithdrawResponse(BaseModel):
    transaction_id: str
    status: str
    message: str
    amount: Decimal
    remaining_balance: Decimal

class TransactionResponse(BaseModel):
    transaction_id: str
    transaction_type: str
    amount: Decimal
    status: str
    payment_method: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class HistoryResponse(BaseModel):
    transactions: List[TransactionResponse]
    total_count: int

class StatementResponse(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    total_credit: Decimal
    total_debit: Decimal
    opening_balance: Decimal
    closing_balance: Decimal
    transactions: List[TransactionResponse]

class TransferRequest(BaseModel):
    receiver_wallet_number: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Wallet number of the receiver"
    )
    amount: Decimal = Field(
        ...,
        gt=0,
        description="Amount to transfer"
    )
    description: Optional[str] = None

class TransferResponse(BaseModel):
    transaction_id: str
    status: str
    message: str
    amount: Decimal
    remaining_balance: Decimal

class LimitsResponse(BaseModel):
    daily_limit: Decimal
    monthly_limit: Decimal
    max_transaction_amount: Decimal
    min_transaction_amount: Decimal

class BlockWalletRequest(BaseModel):
    reason: Optional[str] = None

class BlockWalletResponse(BaseModel):
    wallet_id: int
    status: str
    message: str

class UnblockWalletRequest(BaseModel):
    reason: Optional[str] = None

class UnblockWalletResponse(BaseModel):
    wallet_id: int
    status: str
    message: str
