"""AuthController: registration, login/logout, dashboard and profile (FR-01, FR-02, FR-03)."""
import re
from datetime import date

from flask import Blueprint, flash, redirect, request, session, url_for

from controllers.common.auth_utils import current_user, login_required
from controllers.common.form_utils import parse_date, parse_number
from models.user import User
from services import units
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

        # FR-21: the unit system the user picked, and the height and weight they typed in it.
        clean["units"] = self._unit_system(form, errors)
        clean.update(self._measurements(form, clean["units"], errors))

        level = (form.get("activity_level") or "").strip().lower()
        if level and level not in User.ACTIVITY_LEVELS:
            errors.append("Choose a valid activity level.")
        clean["activity_level"] = level if level in User.ACTIVITY_LEVELS else ""
        return clean, errors

    # ---------------------------------------------------------------- FR-21
    @staticmethod
    def _unit_system(form, errors):
        """The unit system the profile form asked for, or metric when it did not say."""
        choice = (form.get("units") or units.METRIC).strip().lower()
        if choice not in units.SYSTEMS:
            errors.append("Choose a valid unit system: metric or imperial.")
            return units.METRIC
        return choice

    @staticmethod
    def _measurements(form, system, errors):
        """Height and weight, read in the user's own system and stored in metric.

        The metric form posts height_cm and weight_kg; the imperial form posts height_in
        and weight_lb and they are converted here. A field the form did not show at all
        keeps its stored value, so switching system never wipes a measurement.
        """
        if system == units.IMPERIAL:
            plan = (("height_in", "Height (in)", "height", "height_cm", units.to_cm),
                    ("weight_lb", "Weight (lb)", "weight", "weight_kg", units.to_kg))
        else:
            plan = (("height_cm", "Height (cm)", "height", "height_cm", None),
                    ("weight_kg", "Weight (kg)", "weight", "weight_kg", None))
        clean = {}
        for field, field_label, kind, stored, convert in plan:
            if field not in form:
                continue
            clean[stored] = None
            text = (form.get(field) or "").strip()
            if not text:
                continue
            low, high = units.value_range(kind, system)
            number, error = parse_number(text, low, high, label=field_label)
            if error:
                errors.append(error)
            elif convert is None:
                clean[stored] = number
            else:
                clean[stored] = round(convert(number, system), 1)
        return clean
