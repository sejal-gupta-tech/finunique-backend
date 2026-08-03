# Empty
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel


class WalletTransactionResponse(BaseModel):
    transaction_id: str
    transaction_type: str
    amount: Decimal
    status: str
    payment_method: str | None = None
    description: str | None = None
    created_at: datetime