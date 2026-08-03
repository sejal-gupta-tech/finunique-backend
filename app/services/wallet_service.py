# Empty
import uuid
from decimal import Decimal

from sqlalchemy.orm import Session
from sqlalchemy import select, func
from datetime import datetime

from app.models.wallet import Wallet
from app.models.wallet_transaction import WalletTransaction


def generate_wallet_number():
    return "FINWAL" + uuid.uuid4().hex[:12].upper()


def generate_transaction_id():
    return "TXN" + uuid.uuid4().hex[:16].upper()


def create_wallet(
    db: Session,
    user_id: int
):
    existing_wallet = db.execute(
        select(Wallet).where(
            Wallet.user_id == user_id
        )
    ).scalar_one_or_none()

    if existing_wallet:
        return existing_wallet

    wallet = Wallet(
        user_id=user_id,
        wallet_number=generate_wallet_number(),
        balance=Decimal("0.00"),
        currency="INR",
        status="ACTIVE"
    )

    db.add(wallet)
    db.commit()
    db.refresh(wallet)

    return wallet


def get_wallet(
    db: Session,
    user_id: int
):
    wallet = db.execute(
        select(Wallet).where(
            Wallet.user_id == user_id
        )
    ).scalar_one_or_none()

    return wallet


def add_money(
    db: Session,
    user_id: int,
    amount: Decimal,
    payment_method: str
):
    wallet = get_wallet(db, user_id)

    if not wallet:
        wallet = create_wallet(db, user_id)

    if wallet.status != "ACTIVE":
        raise ValueError("Wallet is not active")

    wallet.balance += amount

    transaction = WalletTransaction(
        wallet_id=wallet.id,
        transaction_id=generate_transaction_id(),
        transaction_type="CREDIT",
        amount=amount,
        status="SUCCESS",
        payment_method=payment_method,
        description="Money added to wallet"
    )

    db.add(transaction)
    db.commit()
    db.refresh(wallet)

    return wallet, transaction


def withdraw_money(
    db: Session,
    user_id: int,
    amount: Decimal,
    withdraw_method: str
):
    wallet = db.execute(
        select(Wallet)
        .where(Wallet.user_id == user_id)
        .with_for_update()
    ).scalar_one_or_none()

    if not wallet:
        raise ValueError("Wallet not found")

    if wallet.status != "ACTIVE":
        raise ValueError("Wallet is not active")

    if wallet.balance < amount:
        raise ValueError("Insufficient wallet balance")

    wallet.balance -= amount

    transaction = WalletTransaction(
        wallet_id=wallet.id,
        transaction_id=generate_transaction_id(),
        transaction_type="DEBIT",
        amount=amount,
        status="SUCCESS",
        payment_method=withdraw_method,
        description="Wallet withdrawal"
    )

    db.add(transaction)

    db.commit()
    db.refresh(wallet)

    return wallet, transaction


def get_wallet_history(
    db: Session,
    user_id: int,
    limit: int = 100,
    offset: int = 0
):
    wallet = get_wallet(db, user_id)
    if not wallet:
        raise ValueError("Wallet not found")

    transactions = db.execute(
        select(WalletTransaction)
        .where(WalletTransaction.wallet_id == wallet.id)
        .order_by(WalletTransaction.created_at.desc())
        .limit(limit)
        .offset(offset)
    ).scalars().all()

    total_count = db.execute(
        select(func.count())
        .select_from(WalletTransaction)
        .where(WalletTransaction.wallet_id == wallet.id)
    ).scalar()

    return transactions, total_count


def get_wallet_statement(
    db: Session,
    user_id: int,
    start_date: datetime = None,
    end_date: datetime = None
):
    wallet = get_wallet(db, user_id)
    if not wallet:
        raise ValueError("Wallet not found")

    query = select(WalletTransaction).where(WalletTransaction.wallet_id == wallet.id)
    
    if start_date:
        query = query.where(WalletTransaction.created_at >= start_date)
    if end_date:
        query = query.where(WalletTransaction.created_at <= end_date)
        
    query = query.order_by(WalletTransaction.created_at.desc())
    
    transactions = db.execute(query).scalars().all()
    
    total_credit = sum(t.amount for t in transactions if t.transaction_type == "CREDIT")
    total_debit = sum(t.amount for t in transactions if t.transaction_type == "DEBIT")
    
    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_credit": total_credit,
        "total_debit": total_debit,
        "opening_balance": Decimal("0.00"),
        "closing_balance": wallet.balance,
        "transactions": transactions
    }
def transfer_money(
    db: Session,
    sender_id: int,
    receiver_wallet_number: str,
    amount: Decimal,
    description: str = None
):
    sender_wallet = db.execute(
        select(Wallet)
        .where(Wallet.user_id == sender_id)
        .with_for_update()
    ).scalar_one_or_none()

    if not sender_wallet:
        raise ValueError("Sender wallet not found")

    if sender_wallet.status != "ACTIVE":
        raise ValueError("Sender wallet is not active")

    if sender_wallet.wallet_number == receiver_wallet_number:
        raise ValueError("Cannot transfer to the same wallet")

    receiver_wallet = db.execute(
        select(Wallet)
        .where(Wallet.wallet_number == receiver_wallet_number)
        .with_for_update()
    ).scalar_one_or_none()

    if not receiver_wallet:
        raise ValueError("Receiver wallet not found")

    if receiver_wallet.status != "ACTIVE":
        raise ValueError("Receiver wallet is not active")

    if sender_wallet.balance < amount:
        raise ValueError("Insufficient wallet balance")

    sender_wallet.balance -= amount
    receiver_wallet.balance += amount

    debit_txn = WalletTransaction(
        wallet_id=sender_wallet.id,
        transaction_id=generate_transaction_id(),
        transaction_type="DEBIT",
        amount=amount,
        status="SUCCESS",
        payment_method="WALLET_TRANSFER",
        description=description or f"Transfer to {receiver_wallet_number}"
    )

    credit_txn = WalletTransaction(
        wallet_id=receiver_wallet.id,
        transaction_id=generate_transaction_id(),
        transaction_type="CREDIT",
        amount=amount,
        status="SUCCESS",
        payment_method="WALLET_TRANSFER",
        description=f"Transfer from {sender_wallet.wallet_number}"
    )

    db.add(debit_txn)
    db.add(credit_txn)

    db.commit()
    db.refresh(sender_wallet)

    return sender_wallet, debit_txn


def get_wallet_limits():
    return {
        "daily_limit": Decimal("50000.00"),
        "monthly_limit": Decimal("200000.00"),
        "max_transaction_amount": Decimal("10000.00"),
        "min_transaction_amount": Decimal("1.00")
    }


def block_wallet(db: Session, user_id: int, reason: str = None):
    wallet = db.execute(
        select(Wallet)
        .where(Wallet.user_id == user_id)
    ).scalar_one_or_none()

    if not wallet:
        raise ValueError("Wallet not found")

    if wallet.status == "BLOCKED":
        raise ValueError("Wallet is already blocked")

    wallet.status = "BLOCKED"
    db.commit()
    db.refresh(wallet)

    return wallet

def unblock_wallet(db: Session, user_id: int, reason: str = None):
    wallet = db.execute(
        select(Wallet)
        .where(Wallet.user_id == user_id)
    ).scalar_one_or_none()

    if not wallet:
        raise ValueError("Wallet not found")

    if wallet.status == "ACTIVE":
        raise ValueError("Wallet is already active")

    wallet.status = "ACTIVE"
    db.commit()
    db.refresh(wallet)

    return wallet

def get_transaction_by_id(db: Session, user_id: int, transaction_id: str):
    wallet = get_wallet(db, user_id)
    if not wallet:
        raise ValueError("Wallet not found")

    transaction = db.execute(
        select(WalletTransaction)
        .where(
            WalletTransaction.wallet_id == wallet.id,
            WalletTransaction.transaction_id == transaction_id
        )
    ).scalar_one_or_none()

    if not transaction:
        raise ValueError("Transaction not found")

    return transaction
