
from datetime import date

from backend.models.database import db


class Budget(db.Model):

    __tablename__ = "budgets"

    id = db.Column(db.Integer, primary_key=True)

    category = db.Column(
        db.String(50),
        nullable=False,
        default="Overall"
    )

    amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    start_date = db.Column(
        db.Date,
        nullable=False,
        default=date.today
    )

    end_date = db.Column(
        db.Date,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=date.today
    )
