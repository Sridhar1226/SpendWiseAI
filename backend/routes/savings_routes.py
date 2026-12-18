
from flask import Blueprint, request, jsonify

from backend.services.savings_service import (
    create_savings_goal,
    get_all_savings_goals,
    add_savings,
    update_savings_goal,
    delete_savings_goal
)

savings_bp = Blueprint(
    "savings",
    __name__,
    url_prefix="/api/savings"
)


@savings_bp.route("", methods=["POST"])
def create_goal():
    try:
        data = request.get_json(silent=True) or {}

        result = create_savings_goal(
            data.get("name"),
            data.get("target_amount"),
            data.get("target_date")
        )

        return jsonify({
            "success": True,
            "message": "Savings goal created",
            "goal": result
        }), 201

    except ValueError as error:
        return jsonify({"success": False, "error": str(error)}), 400


@savings_bp.route("", methods=["GET"])
def get_goals():
    return jsonify({
        "success": True,
        "goals": get_all_savings_goals()
    })


@savings_bp.route("/<int:goal_id>/add", methods=["POST"])
def save_money(goal_id):
    try:
        data = request.get_json(silent=True) or {}

        result = add_savings(goal_id, data.get("amount"))

        return jsonify({
            "success": True,
            "message": "Savings added successfully",
            "goal": result
        })

    except ValueError as error:
        return jsonify({"success": False, "error": str(error)}), 400


@savings_bp.route("/<int:goal_id>", methods=["PUT"])
def edit_goal(goal_id):
    try:
        data = request.get_json(silent=True) or {}

        return jsonify({
            "success": True,
            "goal": update_savings_goal(goal_id, data)
        })

    except ValueError as error:
        return jsonify({"success": False, "error": str(error)}), 400


@savings_bp.route("/<int:goal_id>", methods=["DELETE"])
def remove_goal(goal_id):
    try:
        return jsonify({
            "success": True,
            "data": delete_savings_goal(goal_id)
        })

    except ValueError as error:
        return jsonify({"success": False, "error": str(error)}), 404
