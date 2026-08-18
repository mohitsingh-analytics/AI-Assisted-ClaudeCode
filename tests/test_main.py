import pytest
from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base
from app.main import app, get_db


@pytest.fixture
def db_session():
    """Create a fresh in-memory SQLite database for each test."""
    # Use check_same_thread=False to allow TestClient (different thread) to access the DB
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def client(db_session):
    """Create a test client with test database session."""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


class TestExpenseSubmission:
    """Test POST /expenses endpoint."""

    def test_submit_valid_expense(self, client):
        """Test submitting a valid expense."""
        response = client.post(
            "/expenses",
            json={"amount": 2575, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["original_currency"] == "USD"
        assert data["original_amount_minor"] == 2575
        assert data["amount_inr_paise"] == 212584
        assert data["status"] == "SUBMITTED"
        assert data["exchange_rate"] == 82.557  # Serialized as float

    def test_submit_expense_creates_with_submitted_status(self, client):
        """Test that submitted expenses have SUBMITTED status."""
        response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "EUR"},
            params={"exchange_rate": "90.0000"},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "SUBMITTED"

    def test_submit_expense_missing_currency(self, client):
        """Test that missing currency is rejected."""
        response = client.post(
            "/expenses",
            json={"amount": 1000},
            params={"exchange_rate": "82.5570"},
        )

        assert response.status_code == 422  # Validation error

    def test_submit_expense_invalid_currency_length(self, client):
        """Test that invalid currency length is rejected."""
        response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USDA"},
            params={"exchange_rate": "82.5570"},
        )

        assert response.status_code == 422  # Validation error

    def test_submit_expense_unsupported_currency(self, client):
        """Test that unsupported currency returns 400."""
        response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "XYZ"},
            params={"exchange_rate": "82.5570"},
        )

        assert response.status_code == 400
        assert "Unsupported currency" in response.json()["detail"]

    def test_submit_expense_missing_exchange_rate(self, client):
        """Test that missing exchange_rate is rejected."""
        response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
        )

        assert response.status_code == 422  # Missing query parameter

    def test_submit_expense_invalid_exchange_rate(self, client):
        """Test that invalid exchange_rate is rejected."""
        response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
            params={"exchange_rate": "0"},  # Must be > 0
        )

        assert response.status_code == 422

    def test_submit_expense_response_has_timestamp(self, client):
        """Test that response includes submitted_at timestamp."""
        response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )

        assert response.status_code == 201
        data = response.json()
        assert "submitted_at" in data
        assert data["submitted_at"] is not None


class TestExpenseApproval:
    """Test PATCH /expenses/{id}/approve endpoint."""

    def test_approve_submitted_expense(self, client):
        """Test approving a submitted expense."""
        # First, submit an expense
        submit_response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )
        expense_id = submit_response.json()["id"]

        # Then approve it
        approve_response = client.patch(f"/expenses/{expense_id}/approve")

        assert approve_response.status_code == 200
        data = approve_response.json()
        assert data["id"] == expense_id
        assert data["status"] == "APPROVED"

    def test_approve_nonexistent_expense(self, client):
        """Test that approving nonexistent expense returns 404."""
        response = client.patch("/expenses/9999/approve")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_approve_already_approved_expense(self, client):
        """Test that approving an already approved expense fails."""
        # Submit and approve
        submit_response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )
        expense_id = submit_response.json()["id"]

        client.patch(f"/expenses/{expense_id}/approve")

        # Try to approve again
        response = client.patch(f"/expenses/{expense_id}/approve")

        assert response.status_code == 400
        assert "Cannot approve" in response.json()["detail"]

    def test_approve_rejected_expense(self, client):
        """Test that approving a rejected expense fails."""
        # Submit and reject
        submit_response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )
        expense_id = submit_response.json()["id"]

        client.patch(f"/expenses/{expense_id}/reject")

        # Try to approve
        response = client.patch(f"/expenses/{expense_id}/approve")

        assert response.status_code == 400
        assert "Cannot approve" in response.json()["detail"]


class TestExpenseRejection:
    """Test PATCH /expenses/{id}/reject endpoint."""

    def test_reject_submitted_expense(self, client):
        """Test rejecting a submitted expense."""
        # First, submit an expense
        submit_response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )
        expense_id = submit_response.json()["id"]

        # Then reject it
        reject_response = client.patch(f"/expenses/{expense_id}/reject")

        assert reject_response.status_code == 200
        data = reject_response.json()
        assert data["id"] == expense_id
        assert data["status"] == "REJECTED"

    def test_reject_nonexistent_expense(self, client):
        """Test that rejecting nonexistent expense returns 404."""
        response = client.patch("/expenses/9999/reject")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_reject_already_rejected_expense(self, client):
        """Test that rejecting an already rejected expense fails."""
        # Submit and reject
        submit_response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )
        expense_id = submit_response.json()["id"]

        client.patch(f"/expenses/{expense_id}/reject")

        # Try to reject again
        response = client.patch(f"/expenses/{expense_id}/reject")

        assert response.status_code == 400
        assert "Cannot reject" in response.json()["detail"]

    def test_reject_approved_expense(self, client):
        """Test that rejecting an approved expense fails."""
        # Submit and approve
        submit_response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )
        expense_id = submit_response.json()["id"]

        client.patch(f"/expenses/{expense_id}/approve")

        # Try to reject
        response = client.patch(f"/expenses/{expense_id}/reject")

        assert response.status_code == 400
        assert "Cannot reject" in response.json()["detail"]


class TestExpenseWorkflow:
    """Test complete expense workflows."""

    def test_full_approval_workflow(self, client):
        """Test full workflow: submit → approve."""
        # Submit
        submit_response = client.post(
            "/expenses",
            json={"amount": 2575, "currency": "USD"},
            params={"exchange_rate": "82.5570"},
        )
        assert submit_response.status_code == 201
        expense_id = submit_response.json()["id"]

        # Verify submitted
        submitted = submit_response.json()
        assert submitted["status"] == "SUBMITTED"

        # Approve
        approve_response = client.patch(f"/expenses/{expense_id}/approve")
        assert approve_response.status_code == 200
        approved = approve_response.json()
        assert approved["status"] == "APPROVED"
        assert approved["id"] == expense_id

    def test_full_rejection_workflow(self, client):
        """Test full workflow: submit → reject."""
        # Submit
        submit_response = client.post(
            "/expenses",
            json={"amount": 1000, "currency": "EUR"},
            params={"exchange_rate": "90.0000"},
        )
        assert submit_response.status_code == 201
        expense_id = submit_response.json()["id"]

        # Reject
        reject_response = client.patch(f"/expenses/{expense_id}/reject")
        assert reject_response.status_code == 200
        rejected = reject_response.json()
        assert rejected["status"] == "REJECTED"
        assert rejected["id"] == expense_id
