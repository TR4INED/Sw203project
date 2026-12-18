"""The calculators domain: BMI, BMR, TDEE and one-rep max (FR-25)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import CalculatorController

BLUEPRINT_NAME = "calculator"
NAV = (
    (55, "Calculators", "calculator.index"),
)


def register(app):
    controller = CalculatorController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/calculators", "index", login_required(controller.index),
                           methods=["GET", "POST"])
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
