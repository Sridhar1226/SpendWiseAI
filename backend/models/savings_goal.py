
from datetime import date

from backend.models.database import db


class SavingsGoal(db.Model):

    __tablename__ = "savings_goals"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        nullable=False
    )

    target_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    current_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False,
        default=0
    )

    target_date = db.Column(
        db.Date,
        nullable=True
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="active"
    )

    created_at = db.Column(
        db.Date,
        nullable=False,
        default=date.today
    )
