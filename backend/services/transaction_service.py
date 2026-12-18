
from datetime import date
from decimal import Decimal, InvalidOperation

from backend.models.database import db
from backend.models.transaction import Transaction


def add_transaction(transaction_type, amount, category, description,
                   transaction_date=None):
    transaction_type = transaction_type.lower().strip()

    if transaction_type not in ["expense", "income"]:
        raise ValueError("Type must be expense or income")

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, TypeError):
        raise ValueError("Invalid amount")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero")

    category = str(category).strip()
    description = str(description).strip()

    if not category or not description:
        raise ValueError("Category and description are required")

    if len(category) > 50 or len(description) > 200:
        raise ValueError("Category or description is too long")

    if transaction_date:
        try:
            transaction_date = date.fromisoformat(
                str(transaction_date)
            )
        except ValueError:
            raise ValueError("Date must be YYYY-MM-DD")
    else:
        transaction_date = date.today()

    transaction = Transaction(
        transaction_type=transaction_type,
        amount=amount,
        category=category,
        description=description,
        transaction_date=transaction_date
    )

    db.session.add(transaction)
    db.session.commit()

    return transaction.to_dict()


def get_all_transactions():
    transactions = Transaction.query.order_by(
        Transaction.transaction_date.desc(),
        Transaction.id.desc()
    ).all()

    return [transaction.to_dict() for transaction in transactions]


def get_today_spending():
    today = date.today()

    transactions = Transaction.query.filter_by(
        transaction_type="expense",
        transaction_date=today
    ).all()

    total = sum(
        (transaction.amount for transaction in transactions),
        Decimal("0.00")
    )

    return {
        "date": today.isoformat(),
        "total_spending": str(total),
        "transactions": [t.to_dict() for t in transactions]
    }


def get_monthly_spending(year=None, month=None):
    today = date.today()

    year = year or today.year
    month = month or today.month

    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12")

    transactions = Transaction.query.filter(
        Transaction.transaction_type == "expense",
        db.extract("year", Transaction.transaction_date) == year,
        db.extract("month", Transaction.transaction_date) == month
    ).all()

    total = sum(
        (transaction.amount for transaction in transactions),
        Decimal("0.00")
    )

    return {
        "year": year,
        "month": month,
        "total_spending": str(total),
        "transactions": [t.to_dict() for t in transactions]
    }


def get_category_spending():
    transactions = Transaction.query.filter_by(
        transaction_type="expense"
    ).all()

    categories = {}

    for transaction in transactions:
        category = transaction.category

        categories[category] = categories.get(
            category, Decimal("0.00")
        ) + transaction.amount

    return {
        category: str(amount)
        for category, amount in categories.items()
    }


def delete_transaction(transaction_id):
    transaction = db.session.get(Transaction, transaction_id)

    if not transaction:
        raise ValueError("Transaction not found")

    db.session.delete(transaction)
    db.session.commit()

    return {"message": "Transaction deleted successfully"}
