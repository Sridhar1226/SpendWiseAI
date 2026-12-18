
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from backend.models.database import db
from backend.models.budget import Budget
from backend.models.transaction import Transaction


def create_budget(category, amount, start_date, end_date):
    category = str(category).strip()

    if not category:
        raise ValueError("Category is required")

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, TypeError):
        raise ValueError("Invalid budget amount")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Budget amount must be greater than zero")

    try:
        start_date = date.fromisoformat(str(start_date))
        end_date = date.fromisoformat(str(end_date))
    except (ValueError, TypeError):
        raise ValueError("Dates must be in YYYY-MM-DD format")

    if start_date > end_date:
        raise ValueError("Start date cannot be after end date")

    budget = Budget(
        category=category,
        amount=amount,
        start_date=start_date,
        end_date=end_date
    )

    db.session.add(budget)
    db.session.commit()

    return budget.to_dict() if hasattr(budget, "to_dict") else {
        "id": budget.id,
        "category": budget.category,
        "amount": str(budget.amount),
        "start_date": budget.start_date.isoformat(),
        "end_date": budget.end_date.isoformat()
    }


def get_all_budgets():
    budgets = Budget.query.order_by(Budget.id.desc()).all()

    return [
        {
            "id": b.id,
            "category": b.category,
            "amount": str(b.amount),
            "start_date": b.start_date.isoformat(),
            "end_date": b.end_date.isoformat()
        }
        for b in budgets
    ]


def get_budget_status(budget_id):
    budget = db.session.get(Budget, budget_id)

    if not budget:
        raise ValueError("Budget not found")

    query = Transaction.query.filter(
        Transaction.transaction_type == "expense",
        Transaction.transaction_date >= budget.start_date,
        Transaction.transaction_date <= budget.end_date
    )

    if budget.category.lower() != "overall":
        query = query.filter(
            db.func.lower(Transaction.category) ==
            budget.category.lower()
        )

    transactions = query.all()

    spent = sum(
        (t.amount for t in transactions),
        Decimal("0.00")
    )

    remaining = budget.amount - spent
    percentage = (spent / budget.amount) * Decimal("100")

    return {
        "id": budget.id,
        "category": budget.category,
        "budget_amount": str(budget.amount),
        "spent": str(spent),
        "remaining": str(remaining),
        "utilization_percentage": round(float(percentage), 2),
        "exceeded": spent > budget.amount,
        "start_date": budget.start_date.isoformat(),
        "end_date": budget.end_date.isoformat()
    }


def update_budget(budget_id, data):
    budget = db.session.get(Budget, budget_id)

    if not budget:
        raise ValueError("Budget not found")

    if "category" in data:
        category = str(data["category"]).strip()

        if not category:
            raise ValueError("Category cannot be empty")

        budget.category = category

    if "amount" in data:
        try:
            amount = Decimal(str(data["amount"]))
        except (InvalidOperation, TypeError):
            raise ValueError("Invalid budget amount")

        if not amount.is_finite() or amount <= 0:
            raise ValueError("Budget amount must be greater than zero")

        budget.amount = amount

    if "start_date" in data:
        try:
            budget.start_date = date.fromisoformat(
                str(data["start_date"])
            )
        except ValueError:
            raise ValueError("Invalid start date")

    if "end_date" in data:
        try:
            budget.end_date = date.fromisoformat(
                str(data["end_date"])
            )
        except ValueError:
            raise ValueError("Invalid end date")

    if budget.start_date > budget.end_date:
        raise ValueError("Start date cannot be after end date")

    db.session.commit()

    return {
        "id": budget.id,
        "category": budget.category,
        "amount": str(budget.amount),
        "start_date": budget.start_date.isoformat(),
        "end_date": budget.end_date.isoformat()
    }


def delete_budget(budget_id):
    budget = db.session.get(Budget, budget_id)

    if not budget:
        raise ValueError("Budget not found")

    db.session.delete(budget)
    db.session.commit()

    return {"message": "Budget deleted successfully"}
