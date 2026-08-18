from decimal import Decimal

from fastapi import FastAPI, HTTPException, Depends, Query, status
from sqlalchemy.orm import Session

from app.db import init_db, SessionLocal
from app.models import Expense
from app.schemas import ExpenseSubmitRequest, ExpenseResponse
from app.services import submit_expense

app = FastAPI(
    title="ExpenseFlow",
    description="Expense submission and approval API",
    version="0.1.0",
)


# Dependency: Database session
def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Startup events
@app.on_event("startup")
def startup_event():
    """Initialize database on startup."""
    init_db()


# Routes
@app.post("/expenses", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def submit_expense_endpoint(
    request: ExpenseSubmitRequest,
    exchange_rate: Decimal = Query(
        ...,
        gt=0,
        description="Exchange rate from original currency to INR (e.g., 82.557 for USD)",
    ),
    db: Session = Depends(get_db),
):
    """
    Submit a new expense.

    The expense amount is converted from the original currency to INR using
    the provided exchange rate. The expense is persisted with status=SUBMITTED.

    Query parameters:
    - exchange_rate: FX rate to convert from original currency to INR

    Returns:
    - Submitted expense with id, original amount, INR amount, and status.
    """
    try:
        expense = submit_expense(request, exchange_rate, db)
        return ExpenseResponse.model_validate(expense)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@app.patch("/expenses/{expense_id}/approve", response_model=ExpenseResponse)
def approve_expense(
    expense_id: int,
    db: Session = Depends(get_db),
):
    """
    Approve a submitted expense.

    Only expenses with status=SUBMITTED can be approved.
    Transitions: SUBMITTED → APPROVED.

    Parameters:
    - expense_id: ID of the expense to approve

    Returns:
    - Approved expense with updated status.

    Errors:
    - 404: Expense not found
    - 400: Invalid state transition (not in SUBMITTED state)
    """
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense {expense_id} not found",
        )

    if expense.status != "SUBMITTED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot approve expense with status {expense.status}. Only SUBMITTED expenses can be approved.",
        )

    expense.status = "APPROVED"
    db.commit()
    db.refresh(expense)

    return ExpenseResponse.model_validate(expense)


@app.patch("/expenses/{expense_id}/reject", response_model=ExpenseResponse)
def reject_expense(
    expense_id: int,
    db: Session = Depends(get_db),
):
    """
    Reject a submitted expense.

    Only expenses with status=SUBMITTED can be rejected.
    Transitions: SUBMITTED → REJECTED.

    Parameters:
    - expense_id: ID of the expense to reject

    Returns:
    - Rejected expense with updated status.

    Errors:
    - 404: Expense not found
    - 400: Invalid state transition (not in SUBMITTED state)
    """
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense {expense_id} not found",
        )

    if expense.status != "SUBMITTED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot reject expense with status {expense.status}. Only SUBMITTED expenses can be rejected.",
        )

    expense.status = "REJECTED"
    db.commit()
    db.refresh(expense)

    return ExpenseResponse.model_validate(expense)
