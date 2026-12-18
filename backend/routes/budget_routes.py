
from flask import Blueprint, request, jsonify

from backend.services.budget_service import (
    create_budget,
    get_all_budgets,
    get_budget_status,
    update_budget,
    delete_budget
)

budget_bp = Blueprint(
    "budgets",
    __name__,
    url_prefix="/api/budgets"
)


@budget_bp.route("", methods=["POST"])
def add_budget():
    try:
        data = request.get_json(silent=True) or {}

        result = create_budget(
            category=data.get("category", "Overall"),
            amount=data.get("amount"),
            start_date=data.get("start_date"),
            end_date=data.get("end_date")
        )

        return jsonify({
            "success": True,
            "message": "Budget created successfully",
            "budget": result
        }), 201

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "Unable to create budget"
        }), 500


@budget_bp.route("", methods=["GET"])
def budgets():
    return jsonify({
        "success": True,
        "budgets": get_all_budgets()
    })


@budget_bp.route("/<int:budget_id>/status", methods=["GET"])
def budget_status(budget_id):
    try:
        return jsonify({
            "success": True,
            "data": get_budget_status(budget_id)
        })

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 404


@budget_bp.route("/<int:budget_id>", methods=["PUT"])
def edit_budget(budget_id):
    try:
        data = request.get_json(silent=True) or {}

        return jsonify({
            "success": True,
            "message": "Budget updated successfully",
            "budget": update_budget(budget_id, data)
        })

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "error": "Unable to update budget"
        }), 500


@budget_bp.route("/<int:budget_id>", methods=["DELETE"])
def remove_budget(budget_id):
    try:
        return jsonify({
            "success": True,
            "data": delete_budget(budget_id)
        })

    except ValueError as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 404
