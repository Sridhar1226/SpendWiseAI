
from flask import Blueprint, jsonify, request

from backend.services.analytics_service import (
    get_financial_summary,
    get_monthly_summary,
    get_category_analytics,
    get_daily_analytics,
    get_average_daily_spending
)

analytics_bp = Blueprint(
    "analytics",
    __name__,
    url_prefix="/api/analytics"
)


@analytics_bp.route("/summary", methods=["GET"])
def financial_summary():
    return jsonify({
        "success": True,
        "data": get_financial_summary()
    })


@analytics_bp.route("/monthly", methods=["GET"])
def monthly_analytics():
    try:
        year = request.args.get("year", type=int)
        month = request.args.get("month", type=int)

        return jsonify({
            "success": True,
            "data": get_monthly_summary(year, month)
        })

    except ValueError as error:
        return jsonify({
            "success": False,
        "error": str(error)
        }), 400


@analytics_bp.route("/categories", methods=["GET"])
def category_analytics():
    return jsonify({
        "success": True,
        "data": get_category_analytics()
    })


@analytics_bp.route("/daily", methods=["GET"])
def daily_analytics():
    return jsonify({
        "success": True,
        "data": get_daily_analytics()
    })


@analytics_bp.route("/average-daily", methods=["GET"])
def average_daily():
    return jsonify({
        "success": True,
        "data": get_average_daily_spending()
    })
