
from flask import Blueprint, request, jsonify
from backend.models import db, UserProfile

profile_bp = Blueprint("profile", __name__, url_prefix="/api/profile")


def get_profile():
    profile = UserProfile.query.first()

    if not profile:
        profile = UserProfile(
            name="Sridhar",
            currency="INR",
            monthly_income=0
        )
        db.session.add(profile)
        db.session.commit()

    return profile


@profile_bp.route("", methods=["GET"])
def profile_get():
    profile = get_profile()

    return jsonify({
        "success": True,
        "profile": {
            "id": profile.id,
            "name": profile.name,
            "currency": profile.currency,
            "monthly_income": str(profile.monthly_income),
            "budget_cycle_start": profile.budget_cycle_start
        }
    })


@profile_bp.route("", methods=["PUT"])
def profile_update():
    data = request.get_json(silent=True) or {}

    profile = get_profile()

    try:
        name = str(data.get("name", profile.name)).strip()
        currency = str(data.get("currency", profile.currency)).strip()
        monthly_income = float(
            data.get("monthly_income", profile.monthly_income)
        )

        if not name:
            return jsonify({
                "success": False,
                "message": "Name cannot be empty"
            }), 400

        if monthly_income < 0:
            return jsonify({
                "success": False,
                "message": "Income cannot be negative"
            }), 400

        profile.name = name
        profile.currency = currency
        profile.monthly_income = monthly_income

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Profile saved successfully",
            "profile": {
                "id": profile.id,
                "name": profile.name,
                "currency": profile.currency,
                "monthly_income": str(profile.monthly_income),
                "budget_cycle_start": profile.budget_cycle_start
            }
        })

    except Exception as e:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
