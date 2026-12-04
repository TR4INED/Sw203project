"""Smart Health & Fitness Tracker - application entry point (Flask app factory).

Run from the repository root:  python src/app.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask  # noqa: E402

import config  # noqa: E402
from controllers import register_controllers  # noqa: E402
from models.csv_store import store  # noqa: E402


def create_app(test_config=None):
    """Create the Flask app: views = templates, controllers = blueprints, models = CSV data."""
    app = Flask(__name__, template_folder="views/templates", static_folder="views/static")
    app.config.from_object(config.Config)
    if test_config:
        app.config.update(test_config)
    app.config["NAV"] = []  # (order, label, endpoint) entries added by each controller
    store.configure(app.config["DATA_DIR"])
    register_controllers(app)
    return app


if __name__ == "__main__":
    create_app().run(debug=True)
