
from flask import Blueprint, jsonify

from backend.models.database import db
from backend.models.alert import Alert

alert_bp = Blueprint(
    "alerts",
    __name__,
    url_prefix="/api/alerts"
)


@alert_bp.route("", methods=["GET"])
def get_alerts():
    alerts = Alert.query.order_by(Alert.created_at.desc()).all()

    return jsonify({
        "success": True,
        "alerts": [
            {
                "id": a.id,
                "alert_type": a.alert_type,
                "message": a.message,
                "severity": a.severity,
                "is_read": a.is_read,
                "created_at": a.created_at.isoformat()
            }
            for a in alerts
        ]
    })


@alert_bp.route("/<int:alert_id>/read", methods=["PUT"])
def mark_read(alert_id):
    alert = db.session.get(Alert, alert_id)

    if not alert:
        return jsonify({
            "success": False,
            "error": "Alert not found"
        }), 404

    alert.is_read = True
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Alert marked as read"
    })


@alert_bp.route("/<int:alert_id>", methods=["DELETE"])
def delete_alert(alert_id):
    alert = db.session.get(Alert, alert_id)

    if not alert:
        return jsonify({
            "success": False,
            "error": "Alert not found"
        }), 404

    db.session.delete(alert)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Alert deleted successfully"
    })
