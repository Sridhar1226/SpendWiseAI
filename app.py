
from flask import Flask, jsonify, render_template
from config import Config
from backend.models import db

from backend.routes.transaction_routes import transaction_bp
from backend.routes.budget_routes import budget_bp
from backend.routes.savings_routes import savings_bp
from backend.routes.analytics_routes import analytics_bp
from backend.routes.assistant_routes import assistant_bp
from backend.routes.report_routes import report_bp
from backend.routes.profile_routes import profile_bp
from backend.routes.alert_routes import alert_bp

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(transaction_bp)
app.register_blueprint(budget_bp)
app.register_blueprint(savings_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(assistant_bp)
app.register_blueprint(report_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(alert_bp)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "application": "SpendWise AI",
        "status": "healthy"
    })


@app.route("/api")
def api_overview():
    return jsonify({
        "application": "SpendWise AI",
        "modules": [
            "transactions",
            "budgets",
            "savings",
            "analytics",
            "assistant",
            "reports",
            "profile",
            "alerts"
        ],
        "status": "ready"
    })


if __name__ == "__main__":
    app.run(debug=True)
