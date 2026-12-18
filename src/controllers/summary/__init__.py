"""The summary domain: the daily health and fitness summary (FR-15)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import SummaryController

BLUEPRINT_NAME = "summary"
NAV = (
    (15, "Daily summary", "summary.summary"),
)


def register(app):
    controller = SummaryController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/summary", "summary", login_required(controller.summary))
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
