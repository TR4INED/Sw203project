"""The export domain: the signed-in user's own records as one CSV download (FR-24)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import ExportController

BLUEPRINT_NAME = "export"
NAV = (
    (60, "Export", "export.index"),
)


def register(app):
    controller = ExportController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/export", "index", login_required(controller.index))
    blueprint.add_url_rule("/export/download", "download", login_required(controller.download))
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
