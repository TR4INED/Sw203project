"""The goals domain: create, customise and manage fitness goals (FR-12, FR-13)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import GoalController

BLUEPRINT_NAME = "goal"
NAV = (
    (40, "Goals", "goal.index"),
)


def register(app):
    controller = GoalController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/goals", "index", login_required(controller.index))
    blueprint.add_url_rule("/goals/new", "create", login_required(controller.create), methods=["GET", "POST"])
    blueprint.add_url_rule("/goals/<int:goal_id>/edit", "edit", login_required(controller.edit),
                           methods=["GET", "POST"])
    blueprint.add_url_rule("/goals/<int:goal_id>/status", "change_status",
                           login_required(controller.change_status), methods=["POST"])
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
