"""The workouts domain: record, view, edit and delete workouts with a calorie estimate
(FR-04 to FR-07). The blueprint keeps the phase 5 name "tracker", so every url_for and
URL in the templates stays exactly the same."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import TrackerController

BLUEPRINT_NAME = "tracker"
NAV = (
    (20, "Workouts", "tracker.history"),
)


def register(app):
    controller = TrackerController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/workouts", "history", login_required(controller.history))
    blueprint.add_url_rule("/workouts/new", "add_workout", login_required(controller.add_workout),
                           methods=["GET", "POST"])
    blueprint.add_url_rule("/workouts/<int:workout_id>/edit", "edit_workout",
                           login_required(controller.edit_workout), methods=["GET", "POST"])
    blueprint.add_url_rule("/workouts/<int:workout_id>/delete", "delete_workout",
                           login_required(controller.delete_workout), methods=["GET", "POST"])
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
