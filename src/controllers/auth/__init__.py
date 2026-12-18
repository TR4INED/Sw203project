"""The auth domain: registration, login, logout, the dashboard and the profile (FR-01 to FR-03)."""

from flask import Blueprint

from controllers.common.auth_utils import current_user, login_required

from .controller import AuthController

BLUEPRINT_NAME = "auth"
NAV = (
    (10, "Dashboard", "auth.dashboard"),
    (90, "Profile", "auth.profile"),
)


def register(app):
    controller = AuthController()
    blueprint = Blueprint(BLUEPRINT_NAME, __name__)
    blueprint.add_url_rule("/", "home", controller.home)
    blueprint.add_url_rule("/register", "register", controller.register, methods=["GET", "POST"])
    blueprint.add_url_rule("/login", "login", controller.login, methods=["GET", "POST"])
    blueprint.add_url_rule("/logout", "logout", controller.logout, methods=["POST"])
    blueprint.add_url_rule("/dashboard", "dashboard", login_required(controller.dashboard))
    blueprint.add_url_rule("/profile", "profile", login_required(controller.profile), methods=["GET", "POST"])
    app.register_blueprint(blueprint)
    app.context_processor(lambda: {"current_user": current_user()})

    app.config["NAV"].extend(NAV)
