"""The meals domain: meals, food items, the daily calorie total and the calorie target
(FR-08 to FR-11)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import MealController

BLUEPRINT_NAME = "meal"
NAV = (
    (30, "Meals", "meal.view_meals"),
)


def register(app):
    controller = MealController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/meals", "view_meals", login_required(controller.view_meals))
    blueprint.add_url_rule("/meals/new", "add_meal", login_required(controller.add_meal), methods=["GET", "POST"])
    blueprint.add_url_rule("/meals/target", "set_target", login_required(controller.set_target), methods=["POST"])
    blueprint.add_url_rule("/meals/<int:meal_id>/edit", "edit_meal", login_required(controller.edit_meal),
                            methods=["GET", "POST"])
    blueprint.add_url_rule("/meals/<int:meal_id>/delete", "delete_meal", login_required(controller.delete_meal),
                            methods=["GET", "POST"])
    blueprint.add_url_rule("/meals/<int:meal_id>/items/<int:item_id>/delete", "delete_item",
                            login_required(controller.delete_item), methods=["POST"])
    app.register_blueprint(blueprint)

    app.config["NAV"].extend(NAV)
