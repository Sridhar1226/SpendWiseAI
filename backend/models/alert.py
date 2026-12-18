
from datetime import datetime

from backend.models.database import db


class Alert(db.Model):

    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)

    alert_type = db.Column(
        db.String(50),
        nullable=False
    )

    message = db.Column(
        db.String(250),
        nullable=False
    )

    severity = db.Column(
        db.String(20),
        nullable=False,
        default="info"
    )

    is_read = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )
