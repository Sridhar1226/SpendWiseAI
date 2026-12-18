
from flask import Blueprint, request, jsonify

from backend.agent.agent_engine import run_agent

assistant_bp = Blueprint(
    "assistant",
    __name__,
    url_prefix="/api/assistant"
)


@assistant_bp.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    message = data.get("message", "")

    result = run_agent(message)

    status_code = 200 if result["success"] else 400

    return jsonify(result), status_code
