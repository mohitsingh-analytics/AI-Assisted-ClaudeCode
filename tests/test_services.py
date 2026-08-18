import pytest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base
from app.schemas import ExpenseSubmitRequest
from app.services import submit_expense


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh in-memory SQLite database for each test."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


class TestSubmitExpense:
    """Test the submit_expense service function."""

    def test_submit_valid_expense_usd_to_inr(self, db_session):
        """Test submitting a valid USD expense with conversion to INR."""
        request = ExpenseSubmitRequest(amount=2575, currency="USD")
        exchange_rate = Decimal("82.5570")

        expense = submit_expense(request, exchange_rate, db_session)

        assert expense.id is not None
        assert expense.original_currency == "USD"
        assert expense.original_amount_minor == 2575
        # 2575 cents = 25.75 USD
        # 25.75 USD * 82.5570 INR/USD = 2125.84175 INR
        # 2125.84175 INR * 100 paise/INR = 212584.175 paise → 212584
        assert expense.amount_inr_paise == 212584
        assert expense.exchange_rate == Decimal("82.5570")
        assert expense.status == "SUBMITTED"
        assert expense.submitted_at is not None

    def test_submit_expense_with_rounding(self, db_session):
        """Test that rounding works correctly (ROUND_HALF_UP)."""
        # 1000 cents = 10 USD
        # 10 USD * 82.567 INR/USD = 825.67 INR
        # 825.67 INR * 100 paise/INR = 82567 paise
        request = ExpenseSubmitRequest(amount=1000, currency="USD")
        exchange_rate = Decimal("82.567")

        expense = submit_expense(request, exchange_rate, db_session)

        assert expense.amount_inr_paise == 82567

    def test_submit_expense_jpy_to_inr(self, db_session):
        """Test submitting a JPY expense (JPY has 1 unit, no subdivision)."""
        # JPY subdivision is 1 (no fractional yen)
        request = ExpenseSubmitRequest(amount=10000, currency="JPY")
        exchange_rate = Decimal("0.6500")  # 1 JPY = 0.65 INR

        expense = submit_expense(request, exchange_rate, db_session)

        # 10000 JPY * 0.6500 INR/JPY * 100 paise/INR / 1 = 650000 paise = ₹6500
        assert expense.amount_inr_paise == 650000
        assert expense.original_currency == "JPY"

    def test_submit_expense_eur_to_inr(self, db_session):
        """Test submitting a EUR expense."""
        request = ExpenseSubmitRequest(amount=5000, currency="EUR")
        exchange_rate = Decimal("90.5000")

        expense = submit_expense(request, exchange_rate, db_session)

        # 5000 cents = 50 EUR
        # 50 EUR * 90.5000 INR/EUR * 100 paise/INR / 100 = 452500 paise = ₹4525
        assert expense.amount_inr_paise == 452500
        assert expense.original_currency == "EUR"

    def test_submit_expense_creates_submitted_status(self, db_session):
        """Test that submitted expenses always have SUBMITTED status."""
        request = ExpenseSubmitRequest(amount=1000, currency="USD")

        expense = submit_expense(request, Decimal("82.5000"), db_session)

        assert expense.status == "SUBMITTED"

    def test_submit_expense_persists_to_database(self, db_session):
        """Test that submitted expense is persisted and retrievable."""
        request = ExpenseSubmitRequest(amount=1500, currency="GBP")
        exchange_rate = Decimal("100.0000")

        submitted_expense = submit_expense(request, exchange_rate, db_session)

        # Retrieve from database
        from app.models import Expense
        retrieved = db_session.query(Expense).filter(
            Expense.id == submitted_expense.id
        ).first()

        assert retrieved is not None
        assert retrieved.original_currency == "GBP"
        assert retrieved.original_amount_minor == 1500

    def test_submit_expense_unsupported_currency_raises_error(self, db_session):
        """Test that unsupported currencies raise ValueError."""
        request = ExpenseSubmitRequest(amount=1000, currency="XYZ")

        with pytest.raises(ValueError) as exc_info:
            submit_expense(request, Decimal("1.0000"), db_session)

        assert "Unsupported currency" in str(exc_info.value)
        assert "XYZ" in str(exc_info.value)

    def test_submit_expense_preserves_original_amount(self, db_session):
        """Test that the original submission amount is preserved."""
        original_amount = 9999
        request = ExpenseSubmitRequest(amount=original_amount, currency="USD")

        expense = submit_expense(request, Decimal("82.5570"), db_session)

        # Should preserve exactly what user submitted
        assert expense.original_amount_minor == original_amount

    def test_submit_expense_exchange_rate_stored(self, db_session):
        """Test that the exchange rate used is stored with the expense."""
        request = ExpenseSubmitRequest(amount=1000, currency="USD")
        rate = Decimal("82.5570")

        expense = submit_expense(request, rate, db_session)

        # Should be able to verify the rate that was applied
        assert expense.exchange_rate == rate

    def test_submit_multiple_expenses(self, db_session):
        """Test submitting multiple expenses in sequence."""
        from app.models import Expense

        expenses_to_submit = [
            (ExpenseSubmitRequest(amount=1000, currency="USD"), Decimal("82.5570")),
            (ExpenseSubmitRequest(amount=5000, currency="EUR"), Decimal("90.0000")),
            (ExpenseSubmitRequest(amount=10000, currency="JPY"), Decimal("0.6500")),
        ]

        submitted = []
        for request, rate in expenses_to_submit:
            expense = submit_expense(request, rate, db_session)
            submitted.append(expense)

        # Verify all were persisted
        all_expenses = db_session.query(Expense).all()
        assert len(all_expenses) == 3
        assert all(e.status == "SUBMITTED" for e in all_expenses)
