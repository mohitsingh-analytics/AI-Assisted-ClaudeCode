from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy.orm import Session

from app.models import Expense
from app.schemas import ExpenseSubmitRequest


# ISO 4217 currency code to minor unit subdivision
# E.g., USD has 100 cents per dollar, JPY has 1 yen per yen
CURRENCY_SUBDIVISIONS = {
    "AED": 100,
    "AUD": 100,
    "CAD": 100,
    "CHF": 100,
    "CNY": 100,
    "EUR": 100,
    "GBP": 100,
    "HKD": 100,
    "INR": 100,
    "JPY": 1,
    "KRW": 1,
    "MXN": 100,
    "MYR": 100,
    "SGD": 100,
    "THB": 100,
    "USD": 100,
}


def submit_expense(
    request: ExpenseSubmitRequest,
    exchange_rate: Decimal,
    db: Session,
) -> Expense:
    """
    Submit a new expense with currency conversion to INR.

    Converts the submitted amount from the original currency to INR using the provided
    exchange rate. The result is stored as integer paise (minor units of INR).

    Args:
        request: Expense submission request containing amount and currency
        exchange_rate: FX rate for converting original currency to INR (e.g., 82.5570 for USD)
        db: SQLAlchemy session for database persistence

    Returns:
        Persisted Expense object with status=SUBMITTED

    Raises:
        ValueError: If the currency is not supported or parameters are invalid
    """
    # Validate currency is supported
    subdivision = CURRENCY_SUBDIVISIONS.get(request.currency)
    if subdivision is None:
        raise ValueError(
            f"Unsupported currency: {request.currency}. "
            f"Supported: {', '.join(sorted(CURRENCY_SUBDIVISIONS.keys()))}"
        )

    # Calculate INR amount in paise
    # Step 1: Convert from original currency minor units to major units
    # Step 2: Convert from original currency to INR using exchange rate
    # Step 3: Convert from INR to paise (minor units)
    # Example: 2575 cents USD
    #   Step 1: 2575 / 100 = 25.75 USD
    #   Step 2: 25.75 * 82.5570 = 2125.69075 INR
    #   Step 3: 2125.69075 * 100 = 212569.075 paise → 212569
    amount_inr = (Decimal(request.amount) / Decimal(subdivision)) * exchange_rate
    amount_inr_paise = int(
        (amount_inr * Decimal(100)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    )

    # Create expense record
    expense = Expense(
        original_currency=request.currency,
        original_amount_minor=request.amount,
        amount_inr_paise=amount_inr_paise,
        exchange_rate=exchange_rate,
        status="SUBMITTED",
    )

    # Persist
    db.add(expense)
    db.commit()
    db.refresh(expense)

    return expense
