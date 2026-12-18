"""The measurements domain: log body measurements and chart the trend (FR-22)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import MeasurementController

BLUEPRINT_NAME = "measurement"
NAV = (
    (45, "Measurements", "measurement.index"),
)


def register(app):
    controller = MeasurementController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/measurements", "index", login_required(controller.index))
    blueprint.add_url_rule("/measurements/new", "create", login_required(controller.create),
                           methods=["GET", "POST"])
    blueprint.add_url_rule("/measurements/<int:measurement_id>/edit", "edit",
                           login_required(controller.edit), methods=["GET", "POST"])
    blueprint.add_url_rule("/measurements/<int:measurement_id>/delete", "delete",
                           login_required(controller.delete), methods=["GET", "POST"])
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
