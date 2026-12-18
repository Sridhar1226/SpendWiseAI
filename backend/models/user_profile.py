
from backend.models.database import db


class UserProfile(db.Model):

    __tablename__ = "user_profile"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        nullable=False,
        default="User"
    )

    currency = db.Column(
        db.String(10),
        nullable=False,
        default="INR"
    )

    monthly_income = db.Column(
        db.Numeric(12, 2),
        nullable=False,
        default=0
    )

    budget_cycle_start = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )
