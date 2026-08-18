from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, Integer, String, DateTime, Numeric, CheckConstraint

from app.db import Base


class Expense(Base):
    """
    Expense domain entity.

    Represents a submitted expense with original amount/currency and normalized INR amount.
    Status tracks the approval state: SUBMITTED, APPROVED, or REJECTED.

    Monetary amounts are stored as integer minor units (paise for INR, cents for USD, etc.)
    to avoid floating-point precision issues.
    """

    __tablename__ = "expenses"

    # Identity
    id = Column(Integer, primary_key=True, index=True)

    # Original submission (what the user provided)
    original_currency = Column(String(3), nullable=False)
    original_amount_minor = Column(Integer, nullable=False)

    # Normalized to base currency (INR)
    amount_inr_paise = Column(Integer, nullable=False)

    # Conversion transparency (the rate applied to convert)
    exchange_rate = Column(Numeric(precision=10, scale=4), nullable=False)

    # Approval state machine
    status = Column(String(20), nullable=False, default="SUBMITTED")

    # Timeline
    submitted_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Data integrity constraints
    __table_args__ = (
        CheckConstraint("status IN ('SUBMITTED', 'APPROVED', 'REJECTED')"),
        CheckConstraint("amount_inr_paise >= 0"),
        CheckConstraint("original_amount_minor > 0"),
        CheckConstraint("exchange_rate > 0"),
    )
