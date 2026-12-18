"""The routines domain: create, edit and delete workout routines (FR-16, FR-17)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import RoutineController

BLUEPRINT_NAME = "routine"
NAV = (
    (25, "Routines", "routine.index"),
)


def register(app):
    controller = RoutineController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/routines", "index", login_required(controller.index))
    blueprint.add_url_rule("/routines/new", "create", login_required(controller.create), methods=["GET", "POST"])
    blueprint.add_url_rule("/routines/<int:routine_id>", "detail", login_required(controller.detail))
    blueprint.add_url_rule("/routines/<int:routine_id>/edit", "edit", login_required(controller.edit),
                           methods=["GET", "POST"])
    blueprint.add_url_rule("/routines/<int:routine_id>/delete", "delete", login_required(controller.delete),
                           methods=["GET", "POST"])
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
