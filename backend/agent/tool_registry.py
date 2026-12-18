
from datetime import date, timedelta

from backend.services.transaction_service import (
    add_transaction,
    get_today_spending,
    get_monthly_spending,
    get_category_spending
)

from backend.services.analytics_service import (
    get_financial_summary
)

from backend.models.budget import Budget
from backend.models.savings_goal import SavingsGoal
from backend.models.transaction import Transaction


def execute_tool(intent_data):
    intent = intent_data.get("intent")

    if intent == "add_expense":
        result = add_transaction(
            "expense",
            intent_data["amount"],
            intent_data.get("category", "Other"),
            intent_data.get("description", "Expense")
        )
        return f"Expense of ₹{result['amount']} added successfully."

    if intent == "add_income":
        result = add_transaction(
            "income",
            intent_data["amount"],
            intent_data.get("category", "Income"),
            intent_data.get("description", "Income")
        )
        return f"Income of ₹{result['amount']} added successfully."

    if intent == "today_spending":
        result = get_today_spending()
        return f"You spent ₹{result['total_spending']} today."

    if intent == "yesterday_spending":
        yesterday = date.today() - timedelta(days=1)

        transactions = Transaction.query.filter_by(
            transaction_type="expense",
            transaction_date=yesterday
        ).all()

        total = sum(t.amount for t in transactions)
        return f"Yesterday you spent ₹{total}."

    if intent == "monthly_spending":
        result = get_monthly_spending()
        return f"This month's expenses are ₹{result['total_spending']}."

    if intent == "category_spending":
        categories = get_category_spending()
        category = intent_data["category"]

        amount = next(
            (value for key, value in categories.items()
             if key.lower() == category.lower()),
            "0.00"
        )

        return f"You spent ₹{amount} on {category}."

    if intent == "budget_status":
        budgets = Budget.query.all()

        if not budgets:
            return "You haven't created any budgets yet."

        messages = []

        for budget in budgets:
            spent = sum(
                t.amount for t in Transaction.query.filter(
                    Transaction.transaction_type == "expense",
                    Transaction.transaction_date >= budget.start_date,
                    Transaction.transaction_date <= budget.end_date
                ).all()
                if budget.category.lower() == "overall"
                or t.category.lower() == budget.category.lower()
            )

            remaining = budget.amount - spent

            messages.append(
                f"{budget.category}: Budget ₹{budget.amount}, "
                f"spent ₹{spent}, remaining ₹{remaining}"
            )

        return "\n".join(messages)

    if intent == "savings_status":
        goals = SavingsGoal.query.all()

        if not goals:
            return "You haven't created any savings goals yet."

        return "\n".join(
            f"{g.name}: ₹{g.current_amount} saved out of ₹{g.target_amount}"
            for g in goals
        )

    if intent == "financial_summary":
        result = get_financial_summary()

        return (
            f"Total income: ₹{result['total_income']}\n"
            f"Total expenses: ₹{result['total_expenses']}\n"
            f"Net balance: ₹{result['net_balance']}"
        )

    if intent == "help":
        return (
            "I can help you with:\n"
            "- Today's spending\n"
            "- Yesterday's spending\n"
            "- Monthly expenses\n"
            "- Category spending\n"
            "- Adding expenses\n"
            "- Adding income\n"
            "- Budget status\n"
            "- Savings progress\n"
            "- Financial summary"
        )

    return "Sorry, I didn't understand. Type 'help' to see what I can do."
