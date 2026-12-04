"""AuthController: registration, login/logout, dashboard and profile (FR-01, FR-02, FR-03)."""
import re
from datetime import date

from flask import Blueprint, flash, redirect, request, session, url_for

from controllers.auth_utils import current_user, login_required
from controllers.form_utils import parse_date, parse_number
from models.user import User
from views.auth_view import AuthView

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthController:
    def home(self):
        if current_user():
            return redirect(url_for("auth.dashboard"))
        return redirect(url_for("auth.login"))

    # ---------------------------------------------------------------- FR-01
    def register(self):
        if request.method == "GET":
            return AuthView.register_page()
        form = request.form
        errors = self._validate_registration(form)
        if errors:
            return AuthView.register_page(errors=errors, form=form), 400
        try:
            User.create(form["name"].strip(), form["email"].strip().lower(), form["password"])
        except OSError:
            errors = ["The account could not be created. Please try again."]
            return AuthView.register_page(errors=errors, form=form), 500
        flash("Account created. You can now log in.", "success")
        return redirect(url_for("auth.login"))

    def _validate_registration(self, form):
        errors = []
        name = (form.get("name") or "").strip()
        email = (form.get("email") or "").strip().lower()
        password = form.get("password") or ""
        if not name:
            errors.append("Name is required.")
        elif len(name) > 80:
            errors.append("Name must be at most 80 characters.")
        if not email:
            errors.append("Email address is required.")
        elif not EMAIL_PATTERN.match(email):
            errors.append("Enter a valid email address.")
        elif User.email_exists(email):
            errors.append("This email address is already registered.")
        if not password:
            errors.append("Password is required.")
        elif len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
            errors.append("Password must be at least 8 characters and contain a letter and a number.")
        elif password != (form.get("confirm_password") or ""):
            errors.append("The two passwords do not match.")
        if not form.get("accept_disclaimer"):
            errors.append("You must accept the health disclaimer to register.")
        return errors

    # ---------------------------------------------------------------- FR-02
    def login(self):
        if request.method == "GET":
            return AuthView.login_page(next_url=request.args.get("next", ""))
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        next_url = request.form.get("next", "")
        if not email or not password:
            return AuthView.login_page(["Please enter your email address and password."], email, next_url), 400
        user = User.find_by_email(email)
        if user is None or not user.verify_password(password):
            return AuthView.login_page(["Incorrect email address or password."], email, next_url), 401
        session.clear()
        session["user_id"] = user.user_id
        if next_url.startswith("/") and not next_url.startswith("//"):
            return redirect(next_url)
        return redirect(url_for("auth.dashboard"))

    def logout(self):
        session.clear()
        flash("You have been logged out.", "info")
        return redirect(url_for("auth.login"))

    def dashboard(self):
        return AuthView.dashboard_page(current_user())

    # ---------------------------------------------------------------- FR-03
    def profile(self):
        if request.method == "POST":
            return self.update_profile()
        return self.view_profile()

    def view_profile(self):
        return AuthView.profile_page(current_user())

    def update_profile(self):
        user = current_user()
        clean, errors = self._validate_profile(request.form)
        if errors:
            return AuthView.profile_page(user, errors=errors, form=request.form), 400
        try:
            user.update_profile(**clean)
        except OSError:
            errors = ["The profile could not be saved. Your previous information was kept."]
            return AuthView.profile_page(user, errors=errors, form=request.form), 500
        flash("Profile updated.", "success")
        return redirect(url_for("auth.profile"))

    def _validate_profile(self, form):
        errors = []
        clean = {}
        name = (form.get("name") or "").strip()
        if not name:
            errors.append("Name is required.")
        elif len(name) > 80:
            errors.append("Name must be at most 80 characters.")
        clean["name"] = name

        birth_text = (form.get("birth_date") or "").strip()
        clean["birth_date"] = ""
        if birth_text:
            birth, error = parse_date(birth_text, label="Date of birth")
            if error:
                errors.append(error)
            elif date.today().year - birth.year > 120:
                errors.append("Date of birth is not realistic.")
            else:
                clean["birth_date"] = birth.isoformat()

        sex = (form.get("sex") or "").strip().lower()
        if sex and sex not in User.SEXES:
            errors.append("Choose a valid option for sex.")
        clean["sex"] = sex if sex in User.SEXES else ""

        for field, label, low, high in (("height_cm", "Height (cm)", 50, 260),
                                        ("weight_kg", "Weight (kg)", 20, 400)):
            text = (form.get(field) or "").strip()
            clean[field] = None
            if text:
                number, error = parse_number(text, low, high, label=label)
                if error:
                    errors.append(error)
                else:
                    clean[field] = number

        level = (form.get("activity_level") or "").strip().lower()
        if level and level not in User.ACTIVITY_LEVELS:
            errors.append("Choose a valid activity level.")
        clean["activity_level"] = level if level in User.ACTIVITY_LEVELS else ""
        return clean, errors


def register(app):
    controller = AuthController()
    blueprint = Blueprint("auth", __name__)
    blueprint.add_url_rule("/", "home", controller.home)
    blueprint.add_url_rule("/register", "register", controller.register, methods=["GET", "POST"])
    blueprint.add_url_rule("/login", "login", controller.login, methods=["GET", "POST"])
    blueprint.add_url_rule("/logout", "logout", controller.logout, methods=["POST"])
    blueprint.add_url_rule("/dashboard", "dashboard", login_required(controller.dashboard))
    blueprint.add_url_rule("/profile", "profile", login_required(controller.profile), methods=["GET", "POST"])
    app.register_blueprint(blueprint)
    app.context_processor(lambda: {"current_user": current_user()})
    app.config["NAV"].append((10, "Dashboard", "auth.dashboard"))
    app.config["NAV"].append((90, "Profile", "auth.profile"))
