"""The progress domain: the progress charts (FR-14)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import ProgressController

BLUEPRINT_NAME = "progress"
NAV = (
    (35, "Progress", "progress.index"),
)


def register(app):
    controller = ProgressController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/progress", "index", login_required(controller.index))
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
