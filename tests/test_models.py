import pytest
from datetime import datetime
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from app.db import Base
from app.models import Expense


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh in-memory SQLite database for each test."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


class TestExpenseModel:
    """Test the Expense SQLAlchemy model."""

    def test_expense_creation_with_all_fields(self, db_session):
        """Test creating an expense with all fields specified."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=2575,  # $25.75
            amount_inr_paise=211875,     # ₹2118.75
            exchange_rate=Decimal("82.5570"),
            status="SUBMITTED",
            submitted_at=datetime.utcnow()
        )
        db_session.add(expense)
        db_session.commit()

        retrieved = db_session.query(Expense).filter(Expense.id == expense.id).first()
        assert retrieved is not None
        assert retrieved.original_currency == "USD"
        assert retrieved.original_amount_minor == 2575
        assert retrieved.amount_inr_paise == 211875
        assert retrieved.exchange_rate == Decimal("82.5570")
        assert retrieved.status == "SUBMITTED"

    def test_expense_default_status(self, db_session):
        """Test that status defaults to SUBMITTED."""
        expense = Expense(
            original_currency="GBP",
            original_amount_minor=5000,
            amount_inr_paise=500000,
            exchange_rate=Decimal("100.0000"),
        )
        db_session.add(expense)
        db_session.commit()

        retrieved = db_session.query(Expense).filter(Expense.id == expense.id).first()
        assert retrieved.status == "SUBMITTED"

    def test_expense_submitted_at_auto_set(self, db_session):
        """Test that submitted_at defaults to current time."""
        before = datetime.utcnow()
        expense = Expense(
            original_currency="EUR",
            original_amount_minor=10000,
            amount_inr_paise=900000,
            exchange_rate=Decimal("90.0000"),
        )
        db_session.add(expense)
        db_session.commit()
        after = datetime.utcnow()

        retrieved = db_session.query(Expense).filter(Expense.id == expense.id).first()
        assert retrieved.submitted_at is not None
        assert before <= retrieved.submitted_at <= after

    def test_valid_status_submitted(self, db_session):
        """Test that SUBMITTED is a valid status."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82500,
            exchange_rate=Decimal("82.5000"),
            status="SUBMITTED"
        )
        db_session.add(expense)
        db_session.commit()
        assert db_session.query(Expense).count() == 1

    def test_valid_status_approved(self, db_session):
        """Test that APPROVED is a valid status."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82500,
            exchange_rate=Decimal("82.5000"),
            status="APPROVED"
        )
        db_session.add(expense)
        db_session.commit()
        assert db_session.query(Expense).count() == 1

    def test_valid_status_rejected(self, db_session):
        """Test that REJECTED is a valid status."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82500,
            exchange_rate=Decimal("82.5000"),
            status="REJECTED"
        )
        db_session.add(expense)
        db_session.commit()
        assert db_session.query(Expense).count() == 1

    def test_invalid_status_rejected(self, db_session):
        """Test that invalid status is rejected by database constraint."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82500,
            exchange_rate=Decimal("82.5000"),
            status="INVALID_STATUS"
        )
        db_session.add(expense)
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_negative_amount_inr_rejected(self, db_session):
        """Test that negative INR amounts are rejected."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=-82500,  # Invalid: negative
            exchange_rate=Decimal("82.5000"),
        )
        db_session.add(expense)
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_zero_amount_inr_allowed(self, db_session):
        """Test that zero INR amount is allowed (valid constraint)."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1,
            amount_inr_paise=0,  # Valid: constraint is >= 0
            exchange_rate=Decimal("0.0001"),
        )
        db_session.add(expense)
        db_session.commit()
        assert db_session.query(Expense).count() == 1

    def test_zero_original_amount_rejected(self, db_session):
        """Test that zero original amount is rejected."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=0,  # Invalid: constraint is > 0
            amount_inr_paise=0,
            exchange_rate=Decimal("82.5000"),
        )
        db_session.add(expense)
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_negative_original_amount_rejected(self, db_session):
        """Test that negative original amount is rejected."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=-1000,  # Invalid
            amount_inr_paise=82500,
            exchange_rate=Decimal("82.5000"),
        )
        db_session.add(expense)
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_zero_exchange_rate_rejected(self, db_session):
        """Test that zero exchange rate is rejected."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=0,
            exchange_rate=Decimal("0.0000"),  # Invalid
        )
        db_session.add(expense)
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_negative_exchange_rate_rejected(self, db_session):
        """Test that negative exchange rate is rejected."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82500,
            exchange_rate=Decimal("-82.5000"),  # Invalid
        )
        db_session.add(expense)
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_currency_code_stored_as_string(self, db_session):
        """Test that currency codes are stored correctly."""
        currencies = ["USD", "EUR", "GBP", "JPY"]
        for currency in currencies:
            expense = Expense(
                original_currency=currency,
                original_amount_minor=1000,
                amount_inr_paise=100000,
                exchange_rate=Decimal("100.0000"),
            )
            db_session.add(expense)
        db_session.commit()

        retrieved = db_session.query(Expense).all()
        assert len(retrieved) == 4
        assert {e.original_currency for e in retrieved} == set(currencies)

    def test_exchange_rate_decimal_precision(self, db_session):
        """Test that exchange rate with 4 decimal places is stored correctly."""
        expense = Expense(
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82557,
            exchange_rate=Decimal("82.5570"),  # 4 decimal places
        )
        db_session.add(expense)
        db_session.commit()

        retrieved = db_session.query(Expense).filter(Expense.id == expense.id).first()
        assert retrieved.exchange_rate == Decimal("82.5570")

    def test_multiple_expenses(self, db_session):
        """Test creating and retrieving multiple expenses."""
        expenses_data = [
            {"currency": "USD", "amount": 2575, "inr": 211875},
            {"currency": "EUR", "amount": 5000, "inr": 450000},
            {"currency": "GBP", "amount": 3000, "inr": 300000},
        ]

        for data in expenses_data:
            expense = Expense(
                original_currency=data["currency"],
                original_amount_minor=data["amount"],
                amount_inr_paise=data["inr"],
                exchange_rate=Decimal("90.0000"),
            )
            db_session.add(expense)
        db_session.commit()

        retrieved = db_session.query(Expense).all()
        assert len(retrieved) == 3
