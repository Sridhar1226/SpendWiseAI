
from datetime import date
from decimal import Decimal, InvalidOperation

from backend.models.database import db
from backend.models.savings_goal import SavingsGoal


def create_savings_goal(name, target_amount, target_date=None):
    name = str(name).strip()

    if not name:
        raise ValueError("Goal name is required")

    try:
        target_amount = Decimal(str(target_amount))
    except (InvalidOperation, TypeError):
        raise ValueError("Invalid target amount")

    if not target_amount.is_finite() or target_amount <= 0:
        raise ValueError("Target amount must be greater than zero")

    if target_date:
        try:
            target_date = date.fromisoformat(str(target_date))
        except ValueError:
            raise ValueError("Target date must be YYYY-MM-DD")

    goal = SavingsGoal(
        name=name,
        target_amount=target_amount,
        target_date=target_date
    )

    db.session.add(goal)
    db.session.commit()

    return goal_to_dict(goal)


def goal_to_dict(goal):
    remaining = max(
        Decimal("0"),
        goal.target_amount - goal.current_amount
    )

    progress = (
        goal.current_amount / goal.target_amount * 100
    )

    return {
        "id": goal.id,
        "name": goal.name,
        "target_amount": str(goal.target_amount),
        "current_amount": str(goal.current_amount),
        "remaining_amount": str(remaining),
        "progress_percentage": round(float(progress), 2),
        "target_date": (
            goal.target_date.isoformat()
            if goal.target_date else None
        ),
        "status": goal.status
    }


def get_all_savings_goals():
    goals = SavingsGoal.query.order_by(SavingsGoal.id.desc()).all()
    return [goal_to_dict(goal) for goal in goals]


def add_savings(goal_id, amount):
    goal = db.session.get(SavingsGoal, goal_id)

    if not goal:
        raise ValueError("Savings goal not found")

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, TypeError):
        raise ValueError("Invalid amount")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero")

    goal.current_amount += amount

    if goal.current_amount >= goal.target_amount:
        goal.status = "completed"

    db.session.commit()

    return goal_to_dict(goal)


def update_savings_goal(goal_id, data):
    goal = db.session.get(SavingsGoal, goal_id)

    if not goal:
        raise ValueError("Savings goal not found")

    if "name" in data:
        name = str(data["name"]).strip()

        if not name:
            raise ValueError("Name cannot be empty")

        goal.name = name

    if "target_amount" in data:
        try:
            amount = Decimal(str(data["target_amount"]))
        except (InvalidOperation, TypeError):
            raise ValueError("Invalid target amount")

        if not amount.is_finite() or amount <= 0:
            raise ValueError("Target must be greater than zero")

        goal.target_amount = amount

    if "target_date" in data:
        value = data["target_date"]

        goal.target_date = (
            date.fromisoformat(str(value)) if value else None
        )

    goal.status = (
        "completed"
        if goal.current_amount >= goal.target_amount
        else "active"
    )

    db.session.commit()

    return goal_to_dict(goal)


def delete_savings_goal(goal_id):
    goal = db.session.get(SavingsGoal, goal_id)

    if not goal:
        raise ValueError("Savings goal not found")

    db.session.delete(goal)
    db.session.commit()

    return {"message": "Savings goal deleted successfully"}
