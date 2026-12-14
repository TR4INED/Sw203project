"""SummaryController: the daily health and fitness summary (FR-15)."""
from datetime import date

from flask import Blueprint, flash, request

from controllers.auth_utils import current_user, login_required
from controllers.form_utils import parse_date
from models.goal import Goal
from models.meal import Meal
from models.workout import Workout
from views.summary_view import SummaryView


class SummaryController:
    def summary(self):
        user = current_user()
        day = date.today()
        requested = (request.args.get("date") or "").strip()
        if requested:
            parsed, error = parse_date(requested, allow_future=True, label="Summary date")
            if error:
                flash(error, "error")
            else:
                day = parsed
        return SummaryView.summary_page(user, day.isoformat(), self._collect(user, day))

    def _collect(self, user, day):
        """Gather the four parts of the summary. Each part fails on its own (FR-15)."""
        day_text = day.isoformat()
        data = {"workouts": None, "nutrition": None, "target": None, "goals": None}

        try:
            workouts = [w for w in Workout.for_user(user.user_id) if w.date == day_text]
            estimated = [w.calories for w in workouts if w.calories is not None]
            data["workouts"] = {
                "count": len(workouts),
                "minutes": sum(w.minutes or 0 for w in workouts),
                "calories": round(sum(estimated), 1),
                "estimated": len(estimated),
                "entries": workouts,
            }
        except OSError:
            data["workouts"] = "unavailable"

        try:
            intake, skipped = Meal.daily_total(user.user_id, day_text)
            data["nutrition"] = {"intake": intake, "skipped": skipped,
                                 "meals": len(Meal.for_user_on(user.user_id, day_text))}
        except OSError:
            data["nutrition"] = "unavailable"

        if user.calorie_target is None:
            data["target"] = None
        elif data["nutrition"] == "unavailable":
            data["target"] = "unavailable"
        else:
            intake = data["nutrition"]["intake"]
            data["target"] = {"target": user.calorie_target, "intake": intake,
                              "remaining": max(user.calorie_target - intake, 0),
                              "exceeded": max(intake - user.calorie_target, 0),
                              "met": intake <= user.calorie_target}

        try:
            data["goals"] = [{"goal": goal, "progress": goal.progress(day)}
                             for goal in Goal.active_for_user(user.user_id)]
        except OSError:
            data["goals"] = "unavailable"
        return data


def register(app):
    controller = SummaryController()
    blueprint = Blueprint("summary", __name__)
    blueprint.add_url_rule("/summary", "summary", login_required(controller.summary))
    app.register_blueprint(blueprint)
    app.config["NAV"].append((15, "Daily summary", "summary.summary"))
