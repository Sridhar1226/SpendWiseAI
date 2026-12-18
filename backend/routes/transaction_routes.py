
from flask import Blueprint, request, jsonify

from backend.services.transaction_service import (
    add_transaction,
    get_all_transactions,
    get_today_spending,
    get_monthly_spending,
    get_category_spending,
    delete_transaction
)

transaction_bp = Blueprint(
    "transactions",
    __name__,
    url_prefix="/api/transactions"
)


@transaction_bp.route("", methods=["POST"])
def create_transaction():
    try:
        data = request.get_json(silent=True) or {}

        result = add_transaction(
            transaction_type=data.get("transaction_type", "expense"),
            amount=data.get("amount"),
            category=data.get("category"),
            description=data.get("description"),
            transaction_date=data.get("transaction_date")
        )

        return jsonify({
            "success": True,
            "message": "Transaction added successfully",
            "transaction": result
        }), 201

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "Unable to add transaction"
        }), 500


@transaction_bp.route("", methods=["GET"])
def transactions():
    return jsonify({
        "success": True,
        "transactions": get_all_transactions()
    })


@transaction_bp.route("/today", methods=["GET"])
def today_spending():
    return jsonify({
        "success": True,
        "data": get_today_spending()
    })


@transaction_bp.route("/monthly", methods=["GET"])
def monthly_spending():
    try:
        year = request.args.get("year", type=int)
        month = request.args.get("month", type=int)

        result = get_monthly_spending(year, month)

        return jsonify({
            "success": True,
            "data": result
        })

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@transaction_bp.route("/categories", methods=["GET"])
def category_spending():
    return jsonify({
        "success": True,
        "categories": get_category_spending()
    })


@transaction_bp.route("/<int:transaction_id>", methods=["DELETE"])
def remove_transaction(transaction_id):
    try:
        result = delete_transaction(transaction_id)

        return jsonify({
            "success": True,
            "data": result
        })

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 404
