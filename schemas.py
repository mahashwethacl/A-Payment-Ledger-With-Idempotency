
from decimal import Decimal
from pydantic import BaseModel, Field


class AccountCreate(BaseModel):
    owner_name: str = Field(min_length=2, max_length=100)
    initial_balance: Decimal = Field(
        default=Decimal("0.00"),
        ge=0
    )


class AccountResponse(BaseModel):
    id: int
    owner_name: str
    balance: Decimal

    model_config = {"from_attributes": True}


class PaymentCreate(BaseModel):
    sender_id: int
    receiver_id: int
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class TransactionResponse(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    amount: Decimal
    status: str


model_config = {"from_attributes": True}

class PaymentCreate(BaseModel):
    sender_id: int
    receiver_id: int
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)