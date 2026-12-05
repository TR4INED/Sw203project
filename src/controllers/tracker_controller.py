"""TrackerController: record, view, edit and delete workouts with a calorie estimate (FR-04 to FR-07)."""
from datetime import date

from flask import Blueprint, flash, redirect, request, url_for

from controllers.auth_utils import current_user, login_required
from controllers.form_utils import parse_date, parse_number
from models.workout import Workout
from services.health_calculator import HealthCalculator
from views.tracker_view import TrackerView


class TrackerController:
    # ---------------------------------------------------------------- FR-05
    def history(self):
        user = current_user()
        try:
            workouts = Workout.for_user(user.user_id)
        except OSError:
            flash("Your workout history is temporarily unavailable. Please try again later.", "error")
            workouts = []
        return TrackerView.history_page(workouts)

    # ---------------------------------------------------------------- FR-04
    def add_workout(self):
        if request.method == "GET":
            return TrackerView.workout_form(form={"date": date.today().isoformat(), "intensity": "medium"})
        user = current_user()
        clean, errors = self._validate(request.form)
        if errors:
            return TrackerView.workout_form(errors=errors, form=request.form), 400
        calories, notice = self._estimate(user, clean)
        try:
            Workout.create(user.user_id, clean["activity"], clean["date"], clean["minutes"],
                           clean["intensity"], clean["reps"], clean["notes"], calories)
        except OSError:
            errors = ["The workout could not be saved. Please try again."]
            return TrackerView.workout_form(errors=errors, form=request.form), 500
        flash("Workout saved.", "success")
        if notice:
            flash(notice, "info")
        return redirect(url_for("tracker.history"))

    # ---------------------------------------------------------------- FR-06
    def edit_workout(self, workout_id):
        user = current_user()
        workout = Workout.get_for_user(workout_id, user.user_id)
        if workout is None:
            flash("That workout was not found.", "error")
            return redirect(url_for("tracker.history"))
        if request.method == "GET":
            form = {"activity": workout.activity, "date": workout.date, "minutes": workout.minutes,
                    "intensity": workout.intensity, "reps": "" if workout.reps is None else workout.reps,
                    "notes": workout.notes}
            return TrackerView.workout_form(title="Edit workout", form=form)
        clean, errors = self._validate(request.form)
        if errors:
            return TrackerView.workout_form(title="Edit workout", errors=errors, form=request.form), 400
        calories, notice = self._estimate(user, clean)
        workout.activity, workout.date, workout.minutes = clean["activity"], clean["date"], clean["minutes"]
        workout.intensity, workout.reps, workout.notes = clean["intensity"], clean["reps"], clean["notes"]
        workout.calories = calories
        try:
            workout.save()
        except OSError:
            errors = ["The workout could not be updated. Your previous data was kept."]
            return TrackerView.workout_form(title="Edit workout", errors=errors, form=request.form), 500
        flash("Workout updated.", "success")
        if notice:
            flash(notice, "info")
        return redirect(url_for("tracker.history"))

    def delete_workout(self, workout_id):
        user = current_user()
        workout = Workout.get_for_user(workout_id, user.user_id)
        if workout is None:
            flash("That workout was not found.", "error")
            return redirect(url_for("tracker.history"))
        if request.method == "GET":
            return TrackerView.confirm_delete_page(workout)  # ask for confirmation first
        try:
            workout.delete()
        except OSError:
            flash("The workout could not be deleted. Please try again.", "error")
            return redirect(url_for("tracker.history"))
        flash("Workout deleted.", "success")
        return redirect(url_for("tracker.history"))

    # ------------------------------------------------------------ helpers
    def _validate(self, form):
        errors = []
        clean = {}
        activity = (form.get("activity") or "").strip()
        if not activity:
            errors.append("Activity name is required.")
        elif len(activity) > 60:
            errors.append("Activity name must be at most 60 characters.")
        clean["activity"] = activity

        workout_date, error = parse_date(form.get("date"), label="Workout date")
        if error:
            errors.append(error)
        clean["date"] = workout_date.isoformat() if workout_date else ""

        minutes, error = parse_number(form.get("minutes"), 1, 1440, integer=True, label="Duration (minutes)")
        if error:
            errors.append(error)
        clean["minutes"] = minutes

        intensity = (form.get("intensity") or "").strip().lower()
        if intensity not in Workout.INTENSITIES:
            errors.append("Choose an intensity: low, medium, or high.")
        clean["intensity"] = intensity

        reps_text = (form.get("reps") or "").strip()
        clean["reps"] = None
        if reps_text:
            reps, error = parse_number(reps_text, 0, 10000, integer=True, label="Repetitions")
            if error:
                errors.append(error)
            else:
                clean["reps"] = reps

        notes = (form.get("notes") or "").strip()
        if len(notes) > 500:
            errors.append("Notes must be at most 500 characters.")
        clean["notes"] = notes
        return clean, errors

    def _estimate(self, user, clean):
        """Return (calories or None, message or None) following FR-07."""
        if user.weight_kg is None:
            return None, "Add your weight in your profile to see a calorie estimate."
        if not HealthCalculator.is_supported(clean["activity"]):
            return None, "No calorie estimate is available for this activity."
        calories = HealthCalculator.estimate_calories(
            clean["activity"], clean["minutes"], clean["intensity"], user.weight_kg)
        if calories is None:
            return None, "A calorie estimate could not be calculated for this workout."
        return calories, None


def register(app):
    controller = TrackerController()
    blueprint = Blueprint("tracker", __name__)
    blueprint.add_url_rule("/workouts", "history", login_required(controller.history))
    blueprint.add_url_rule("/workouts/new", "add_workout", login_required(controller.add_workout),
                           methods=["GET", "POST"])
    blueprint.add_url_rule("/workouts/<int:workout_id>/edit", "edit_workout",
                           login_required(controller.edit_workout), methods=["GET", "POST"])
    blueprint.add_url_rule("/workouts/<int:workout_id>/delete", "delete_workout",
                           login_required(controller.delete_workout), methods=["GET", "POST"])
    app.register_blueprint(blueprint)
    app.config["NAV"].append((20, "Workouts", "tracker.history"))
