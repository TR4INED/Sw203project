"""TrackerView: the pages for logging and reviewing workouts."""
from datetime import date

from flask import render_template

from services.health_calculator import HealthCalculator


class TrackerView:
    @staticmethod
    def workout_form(title="Record a workout", errors=None, form=None):
        return render_template(
            "workouts/form.html", title=title, errors=errors or [], form=form or {},
            activities=HealthCalculator.supported_activities(), today=date.today().isoformat(),
        )

    @staticmethod
    def history_page(workouts):
        return render_template("workouts/history.html", workouts=workouts)

    @staticmethod
    def confirm_delete_page(workout):
        return render_template("workouts/confirm_delete.html", workout=workout)
