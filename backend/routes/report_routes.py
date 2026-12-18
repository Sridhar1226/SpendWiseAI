
from flask import Blueprint, jsonify

from backend.services.analytics_service import (
    get_financial_summary,
    get_monthly_summary,
    get_category_analytics,
    get_average_daily_spending
)

report_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/api/reports"
)


@report_bp.route("/financial", methods=["GET"])
def financial_report():
    return jsonify({
        "success": True,
        "report": get_financial_summary()
    })


@report_bp.route("/monthly", methods=["GET"])
def monthly_report():
    return jsonify({
        "success": True,
        "report": get_monthly_summary()
    })


@report_bp.route("/categories", methods=["GET"])
def category_report():
    return jsonify({
        "success": True,
        "report": get_category_analytics()
    })


@report_bp.route("/spending", methods=["GET"])
def spending_report():
    return jsonify({
        "success": True,
        "report": get_average_daily_spending()
    })
