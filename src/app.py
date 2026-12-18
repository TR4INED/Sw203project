"""Smart Health & Fitness Tracker - the application factory.

Run from the repository root:  python src/app.py
Choose an environment with APP_CONFIG: development (the default), testing, production.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask  # noqa: E402

import config  # noqa: E402
from controllers import register_blueprints  # noqa: E402
from repositories import build_registry, configure  # noqa: E402
from views import register_template_helpers  # noqa: E402


def create_app(config_name=None, overrides=None):
    """Create the Flask app: configuration, then repositories, then the domain blueprints.

    config_name picks development, testing or production (see config.py). It can also be
    a dictionary of settings, which is how the test suite builds an app with its own
    data folder; the dictionary is applied on top of the chosen configuration.
    """
    if isinstance(config_name, dict):  # create_app({"TESTING": True, "DATA_DIR": ...})
        overrides, config_name = config_name, None
    config_name = config_name or os.environ.get("APP_CONFIG") or config.DEFAULT_CONFIG

    app = Flask(__name__, template_folder="views/templates", static_folder="views/static")
    app.config.from_object(config.get_config(config_name))
    app.config.update(config.environment_settings())
    app.config["CONFIG_NAME"] = config_name
    if overrides:
        app.config.update(overrides)

    if (app.config["ENVIRONMENT"] == "production"
            and app.config["SECRET_KEY"] == config.DEFAULT_SECRET_KEY):
        raise RuntimeError(
            "Set SECRET_KEY before starting the application with the production configuration.")
    if app.config["TESTING"] and not app.config.get("DATA_DIR"):
        # Every test app gets its own empty folder, so tests never share or change data.
        app.config["DATA_DIR"] = tempfile.mkdtemp(prefix="sw203-testing-")

    # One set of repositories per app, built for this app's data folder and stored on the
    # app itself: nothing is shared between two apps in the same process.
    repositories = build_registry(app.config["DATA_DIR"])
    app.extensions["repositories"] = repositories
    configure(repositories)

    app.config["NAV"] = []  # (order, label, endpoint) entries, added by each domain
    register_blueprints(app)
    register_template_helpers(app)  # the unit filters every template uses (FR-21)
    return app


if __name__ == "__main__":
    create_app().run(debug=True)
