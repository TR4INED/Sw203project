"""The sharing domain: publish routines, browse shared routines and save copies
(FR-18 to FR-20)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import SharingController

BLUEPRINT_NAME = "sharing"
NAV = (
    (50, "Shared routines", "sharing.index"),
)


def register(app):
    controller = SharingController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/shared", "index", login_required(controller.index))
    blueprint.add_url_rule("/shared/<int:routine_id>", "detail", login_required(controller.detail))
    blueprint.add_url_rule("/shared/<int:routine_id>/publish", "publish",
                           login_required(controller.publish), methods=["POST"])
    blueprint.add_url_rule("/shared/<int:routine_id>/unpublish", "unpublish",
                           login_required(controller.unpublish), methods=["POST"])
    blueprint.add_url_rule("/shared/<int:routine_id>/copy", "copy",
                           login_required(controller.copy), methods=["POST"])
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
