
from datetime import date
from decimal import Decimal

from backend.models.transaction import Transaction


def get_financial_summary():
    transactions = Transaction.query.all()

    total_income = sum(
        (t.amount for t in transactions if t.transaction_type == "income"),
        Decimal("0.00")
    )

    total_expenses = sum(
        (t.amount for t in transactions if t.transaction_type == "expense"),
        Decimal("0.00")
    )

    return {
        "total_income": str(total_income),
        "total_expenses": str(total_expenses),
        "net_balance": str(total_income - total_expenses)
    }


def get_monthly_summary(year=None, month=None):
    today = date.today()
    year = year or today.year
    month = month or today.month

    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12")

    transactions = Transaction.query.filter(
        Transaction.transaction_date >= date(year, month, 1),
        Transaction.transaction_date <= (
            date(year + 1, 1, 1) if month == 12
            else date(year, month + 1, 1)
        )
    ).all()

    income = sum(
        (t.amount for t in transactions if t.transaction_type == "income"),
        Decimal("0.00")
    )

    expenses = sum(
        (t.amount for t in transactions if t.transaction_type == "expense"),
        Decimal("0.00")
    )

    return {
        "year": year,
        "month": month,
        "income": str(income),
        "expenses": str(expenses),
        "balance": str(income - expenses)
    }


def get_category_analytics():
    transactions = Transaction.query.filter_by(
        transaction_type="expense"
    ).all()

    categories = {}

    for transaction in transactions:
        category = transaction.category
        categories[category] = (
            categories.get(category, Decimal("0.00"))
            + transaction.amount
        )

    total = sum(categories.values(), Decimal("0.00"))

    highest_category = (
        max(categories, key=categories.get)
        if categories else None
    )

    return {
        "category_spending": {
            category: str(amount)
            for category, amount in categories.items()
        },
        "highest_spending_category": highest_category,
        "highest_category_amount": (
            str(categories[highest_category])
            if highest_category else "0.00"
        ),
        "total_expenses": str(total)
    }


def get_daily_analytics():
    today = date.today()

    transactions = Transaction.query.filter_by(
        transaction_type="expense",
        transaction_date=today
    ).all()

    total = sum(
        (t.amount for t in transactions),
        Decimal("0.00")
    )

    return {
        "date": today.isoformat(),
        "today_expenses": str(total),
        "transaction_count": len(transactions)
    }


def get_average_daily_spending():
    transactions = Transaction.query.filter_by(
        transaction_type="expense"
    ).all()

    if not transactions:
        return {
            "total_expenses": "0.00",
            "days_with_expenses": 0,
            "average_daily_spending": "0.00"
        }

    daily_totals = {}

    for transaction in transactions:
        day = transaction.transaction_date

        daily_totals[day] = (
            daily_totals.get(day, Decimal("0.00"))
            + transaction.amount
        )

    total = sum(daily_totals.values(), Decimal("0.00"))
    average = total / len(daily_totals)

    return {
        "total_expenses": str(total),
        "days_with_expenses": len(daily_totals),
        "average_daily_spending": str(round(average, 2))
    }
