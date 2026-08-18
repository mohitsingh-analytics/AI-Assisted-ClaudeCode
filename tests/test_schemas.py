import pytest
from datetime import datetime
from decimal import Decimal
from pydantic import ValidationError

from app.schemas import ExpenseSubmitRequest, ExpenseResponse
from app.models import Expense


class TestExpenseSubmitRequest:
    """Test the ExpenseSubmitRequest validation schema."""

    def test_valid_request(self):
        """Test creating a valid expense submission request."""
        request = ExpenseSubmitRequest(amount=2575, currency="USD")
        assert request.amount == 2575
        assert request.currency == "USD"

    def test_valid_request_lowercase_currency(self):
        """Test that lowercase currency codes are normalized to uppercase."""
        request = ExpenseSubmitRequest(amount=1000, currency="eur")
        assert request.currency == "EUR"

    def test_valid_request_mixed_case_currency(self):
        """Test that mixed-case currency codes are normalized."""
        request = ExpenseSubmitRequest(amount=1000, currency="GbP")
        assert request.currency == "GBP"

    def test_zero_amount_rejected(self):
        """Test that zero amount is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ExpenseSubmitRequest(amount=0, currency="USD")
        assert "greater than 0" in str(exc_info.value)

    def test_negative_amount_rejected(self):
        """Test that negative amounts are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ExpenseSubmitRequest(amount=-1000, currency="USD")
        assert "greater than 0" in str(exc_info.value)

    def test_large_amount_accepted(self):
        """Test that large amounts are accepted."""
        request = ExpenseSubmitRequest(amount=999999999, currency="JPY")
        assert request.amount == 999999999

    def test_currency_too_short_rejected(self):
        """Test that currency codes shorter than 3 characters are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ExpenseSubmitRequest(amount=1000, currency="US")
        assert "at least 3 characters" in str(exc_info.value)

    def test_currency_too_long_rejected(self):
        """Test that currency codes longer than 3 characters are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ExpenseSubmitRequest(amount=1000, currency="USDA")
        assert "at most 3 characters" in str(exc_info.value)

    def test_empty_currency_rejected(self):
        """Test that empty currency is rejected."""
        with pytest.raises(ValidationError):
            ExpenseSubmitRequest(amount=1000, currency="")

    def test_whitespace_only_currency_rejected(self):
        """Test that whitespace-only currency is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ExpenseSubmitRequest(amount=1000, currency="   ")
        assert "must not be empty" in str(exc_info.value)

    def test_missing_amount_rejected(self):
        """Test that missing amount is rejected."""
        with pytest.raises(ValidationError):
            ExpenseSubmitRequest(currency="USD")

    def test_missing_currency_rejected(self):
        """Test that missing currency is rejected."""
        with pytest.raises(ValidationError):
            ExpenseSubmitRequest(amount=1000)

    def test_request_serialization(self):
        """Test that request can be serialized to dict."""
        request = ExpenseSubmitRequest(amount=2575, currency="USD")
        data = request.model_dump()
        assert data == {"amount": 2575, "currency": "USD"}


class TestExpenseResponse:
    """Test the ExpenseResponse serialization schema."""

    def test_response_creation_from_dict(self):
        """Test creating a response from a dictionary."""
        now = datetime.utcnow()
        response_data = {
            "id": 1,
            "original_currency": "USD",
            "original_amount_minor": 2575,
            "amount_inr_paise": 211875,
            "exchange_rate": Decimal("82.5570"),
            "status": "SUBMITTED",
            "submitted_at": now,
        }
        response = ExpenseResponse(**response_data)
        assert response.id == 1
        assert response.original_currency == "USD"
        assert response.amount_inr_paise == 211875
        assert response.exchange_rate == Decimal("82.5570")
        assert response.status == "SUBMITTED"

    def test_response_from_expense_model(self):
        """Test creating a response from an Expense model using from_attributes."""
        expense = Expense(
            id=1,
            original_currency="EUR",
            original_amount_minor=5000,
            amount_inr_paise=450000,
            exchange_rate=Decimal("90.0000"),
            status="APPROVED",
            submitted_at=datetime.utcnow(),
        )
        response = ExpenseResponse.model_validate(expense)
        assert response.id == 1
        assert response.original_currency == "EUR"
        assert response.status == "APPROVED"

    def test_response_serialization_to_dict(self):
        """Test serializing response to dictionary."""
        now = datetime.utcnow()
        response = ExpenseResponse(
            id=1,
            original_currency="GBP",
            original_amount_minor=3000,
            amount_inr_paise=300000,
            exchange_rate=Decimal("100.0000"),
            status="REJECTED",
            submitted_at=now,
        )
        data = response.model_dump()
        assert data["id"] == 1
        assert data["original_currency"] == "GBP"
        assert data["amount_inr_paise"] == 300000
        # Serializers are applied in model_dump(), so Decimal becomes float
        assert isinstance(data["exchange_rate"], float)
        assert data["exchange_rate"] == 100.0

    def test_response_serialization_to_json(self):
        """Test serializing response to JSON (with custom encoders)."""
        now = datetime.utcnow()
        response = ExpenseResponse(
            id=1,
            original_currency="JPY",
            original_amount_minor=100000,
            amount_inr_paise=65000,
            exchange_rate=Decimal("0.6500"),
            status="SUBMITTED",
            submitted_at=now,
        )
        json_data = response.model_dump_json()
        assert "JPY" in json_data
        assert "0.65" in json_data or "0.6500" in json_data  # Decimal as float in JSON
        assert now.isoformat() in json_data

    def test_response_with_valid_statuses(self):
        """Test that response accepts all valid status values."""
        now = datetime.utcnow()
        for status in ["SUBMITTED", "APPROVED", "REJECTED"]:
            response = ExpenseResponse(
                id=1,
                original_currency="USD",
                original_amount_minor=1000,
                amount_inr_paise=82500,
                exchange_rate=Decimal("82.5000"),
                status=status,
                submitted_at=now,
            )
            assert response.status == status

    def test_response_decimal_precision(self):
        """Test that Decimal values are preserved with full precision."""
        response = ExpenseResponse(
            id=1,
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82557,
            exchange_rate=Decimal("82.5570"),
            status="SUBMITTED",
            submitted_at=datetime.utcnow(),
        )
        assert response.exchange_rate == Decimal("82.5570")

    def test_response_timestamp_handling(self):
        """Test that datetime values are properly handled."""
        now = datetime(2024, 12, 25, 10, 30, 45)
        response = ExpenseResponse(
            id=1,
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82500,
            exchange_rate=Decimal("82.5000"),
            status="SUBMITTED",
            submitted_at=now,
        )
        assert response.submitted_at == now
        # Check that it serializes to ISO format
        json_data = response.model_dump_json()
        assert "2024-12-25T10:30:45" in json_data

    def test_response_missing_field_rejected(self):
        """Test that response rejects missing required fields."""
        with pytest.raises(ValidationError):
            ExpenseResponse(
                id=1,
                original_currency="USD",
                original_amount_minor=1000,
                # Missing amount_inr_paise
                exchange_rate=Decimal("82.5000"),
                status="SUBMITTED",
                submitted_at=datetime.utcnow(),
            )

    def test_response_invalid_status_accepted_at_schema_level(self):
        """Test that schema-level does not enforce valid statuses (business logic does)."""
        # Note: Schema accepts any string for status.
        # Database constraints enforce valid values.
        # This is intentional: business logic validates, schema doesn't duplicate.
        response = ExpenseResponse(
            id=1,
            original_currency="USD",
            original_amount_minor=1000,
            amount_inr_paise=82500,
            exchange_rate=Decimal("82.5000"),
            status="INVALID_STATUS",  # Schema accepts this
            submitted_at=datetime.utcnow(),
        )
        assert response.status == "INVALID_STATUS"


class TestSchemaIntegration:
    """Test integration between request and response schemas."""

    def test_request_to_response_workflow(self):
        """Test typical workflow: accept request, create expense, return response."""
        # Step 1: User submits request
        request = ExpenseSubmitRequest(amount=2575, currency="USD")

        # Step 2: Business logic would create an Expense (simulated)
        now = datetime.utcnow()
        expense = Expense(
            id=1,
            original_currency=request.currency,
            original_amount_minor=request.amount,
            amount_inr_paise=211875,  # After FX conversion
            exchange_rate=Decimal("82.5570"),
            status="SUBMITTED",
            submitted_at=now,
        )

        # Step 3: API returns response
        response = ExpenseResponse.model_validate(expense)
        assert response.original_currency == request.currency
        assert response.original_amount_minor == request.amount
        assert response.status == "SUBMITTED"
        assert response.id == 1
