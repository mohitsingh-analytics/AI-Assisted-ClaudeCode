from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator, ConfigDict, field_serializer


class ExpenseSubmitRequest(BaseModel):
    """
    Request schema for submitting a new expense.

    The user provides the original amount and currency.
    Conversion to INR and persistence happen in the business layer.
    """

    amount: int = Field(..., gt=0, description="Amount in minor units of the original currency (e.g., cents, paise)")
    currency: str = Field(..., min_length=3, max_length=3, description="ISO 4217 currency code (e.g., USD, EUR, GBP)")

    @field_validator("currency")
    @classmethod
    def currency_must_not_be_empty(cls, v):
        """Ensure currency code is not just whitespace."""
        if not v or v.strip() == "":
            raise ValueError("currency must not be empty")
        return v.upper()


class ExpenseResponse(BaseModel):
    """
    Response schema for returning an expense.

    Represents the current state of an expense in the system.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Unique identifier for the expense")
    original_currency: str = Field(..., description="ISO 4217 currency code of the original submission")
    original_amount_minor: int = Field(..., description="Amount in minor units of the original currency")
    amount_inr_paise: int = Field(..., description="Normalized amount in INR paise")
    exchange_rate: Decimal = Field(..., description="FX rate applied to convert to INR")
    status: str = Field(..., description="Current status: SUBMITTED, APPROVED, or REJECTED")
    submitted_at: datetime = Field(..., description="Timestamp when the expense was submitted")

    @field_serializer("exchange_rate")
    def serialize_exchange_rate(self, value: Decimal) -> float:
        """Serialize Decimal to float for JSON compatibility."""
        return float(value)

    @field_serializer("submitted_at")
    def serialize_submitted_at(self, value: datetime) -> str:
        """Serialize datetime to ISO format string."""
        return value.isoformat()
