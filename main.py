
from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base, get_db
import models
import schemas

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Payment Ledger With Idempotency",
    description="A simulated payment transaction management system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)



@app.get("/")
def home():
    return {
        "message": "Payment Ledger API is running!",
        "status": "Success"
    }


@app.post("/accounts/", response_model=schemas.AccountResponse)
def create_account(
    account: schemas.AccountCreate,
    db: Session = Depends(get_db)
):
    new_account = models.Account(
        owner_name=account.owner_name,
        balance=account.initial_balance
    )

    db.add(new_account)
    db.commit()
    db.refresh(new_account)

    return new_account


@app.get("/accounts/", response_model=list[schemas.AccountResponse])
def get_accounts(db: Session = Depends(get_db)):
    return db.query(models.Account).all()


@app.get("/accounts/{account_id}", response_model=schemas.AccountResponse)
def get_account(account_id: int, db: Session = Depends(get_db)):
    account = db.query(models.Account).filter(
        models.Account.id == account_id
    ).first()

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return account


@app.post("/payments/", response_model=schemas.TransactionResponse)
def make_payment(
    payment: schemas.PaymentCreate,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    db: Session = Depends(get_db)
):
    if not idempotency_key.strip():
        raise HTTPException(
            status_code=400,
            detail="Idempotency key cannot be empty"
        )

    existing_transaction = db.query(models.Transaction).filter(
        models.Transaction.idempotency_key == idempotency_key
    ).first()

    if existing_transaction:
        if (
            existing_transaction.sender_id != payment.sender_id
            or existing_transaction.receiver_id != payment.receiver_id
            or existing_transaction.amount != payment.amount
        ):
            raise HTTPException(
                status_code=409,
                detail="Idempotency key already used for a different payment"
            )

        return existing_transaction

    if payment.sender_id == payment.receiver_id:
        raise HTTPException(
            status_code=400,
            detail="Sender and receiver cannot be the same"
        )

    sender = db.query(models.Account).filter(
        models.Account.id == payment.sender_id
    ).first()

    receiver = db.query(models.Account).filter(
        models.Account.id == payment.receiver_id
    ).first()

    if sender is None or receiver is None:
        raise HTTPException(
            status_code=404,
            detail="Sender or receiver account not found"
        )

    if sender.balance < payment.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    try:
        sender.balance -= payment.amount
        receiver.balance += payment.amount

        transaction = models.Transaction(
            sender_id=sender.id,
            receiver_id=receiver.id,
            amount=payment.amount,
            status="completed",
            idempotency_key=idempotency_key
        )

        db.add(transaction)
        db.flush()

        debit_entry = models.LedgerEntry(
            transaction_id=transaction.id,
            account_id=sender.id,
            entry_type="debit",
            amount=payment.amount
        )

        credit_entry = models.LedgerEntry(
            transaction_id=transaction.id,
            account_id=receiver.id,
            entry_type="credit",
            amount=payment.amount
        )

        db.add(debit_entry)
        db.add(credit_entry)

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Payment failed"
        )

@app.get("/ledger/{account_id}")
def get_ledger_history(
    account_id: int,
    db: Session = Depends(get_db)
):
    account = db.query(models.Account).filter(
        models.Account.id == account_id
    ).first()

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    entries = db.query(models.LedgerEntry).filter(
        models.LedgerEntry.account_id == account_id
    ).order_by(
        models.LedgerEntry.id.desc()
    ).all()

    return entries
@app.get("/transactions/")
def get_transaction_history(db: Session = Depends(get_db)):
    transactions = db.query(models.Transaction).order_by(
        models.Transaction.id.desc()
    ).all()

    return transactions
    
@app.get("/analytics/")
def get_payment_analytics(db: Session = Depends(get_db)):
    transactions = db.query(models.Transaction).all()

    total_transactions = len(transactions)

    successful_transactions = sum(
        1 for transaction in transactions
        if transaction.status == "completed"
    )

    total_amount = sum(
        (transaction.amount for transaction in transactions
         if transaction.status == "completed"),
        0
    )

    return {
        "total_transactions": total_transactions,
        "successful_transactions": successful_transactions,
        "total_payment_amount": total_amount
    }
@app.get("/account-summary/{account_id}")
def get_account_summary(
    account_id: int,
    db: Session = Depends(get_db)
):
    account = db.query(models.Account).filter(
        models.Account.id == account_id
    ).first()

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    sent = db.query(models.Transaction).filter(
        models.Transaction.sender_id == account_id,
        models.Transaction.status == "completed"
    ).all()

    received = db.query(models.Transaction).filter(
        models.Transaction.receiver_id == account_id,
        models.Transaction.status == "completed"
    ).all()

    total_sent = sum((t.amount for t in sent), 0)
    total_received = sum((t.amount for t in received), 0)

    return {
        "account_id": account.id,
        "owner_name": account.owner_name,
        "current_balance": account.balance,
        "total_money_sent": total_sent,
        "total_money_received": total_received
    }