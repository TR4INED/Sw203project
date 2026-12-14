"""GoalController: create, customise and manage fitness goals (FR-12, FR-13)."""
from datetime import date

from flask import Blueprint, flash, redirect, request, url_for

from controllers.auth_utils import current_user, login_required
from controllers.form_utils import parse_date, parse_number
from models.goal import Goal
from views.goal_view import GoalView


class GoalController:
    # ---------------------------------------------------------------- FR-13
    def index(self):
        user = current_user()
        try:
            goals = Goal.for_user(user.user_id)
        except OSError:
            flash("Your goals are temporarily unavailable. Please try again later.", "error")
            goals = []
        return GoalView.list_page([{"goal": goal, "progress": self._progress(goal)} for goal in goals])

    # ---------------------------------------------------------------- FR-12
    def create(self):
        if request.method == "GET":
            start = date.today()
            return GoalView.goal_form(form={"goal_type": "workout_count", "start_date": start.isoformat(),
                                            "target_date": Goal.default_target_date(start)})
        user = current_user()
        clean, errors = self._validate(request.form)
        if errors:
            return GoalView.goal_form(errors=errors, form=request.form), 400
        try:
            Goal.create(user.user_id, clean["goal_type"], clean["target_value"],
                        clean["start_date"], clean["target_date"])
        except OSError:
            errors = ["The goal could not be saved. Please try again."]
            return GoalView.goal_form(errors=errors, form=request.form), 500
        flash("Goal created.", "success")
        return redirect(url_for("goal.index"))

    # ---------------------------------------------------------------- FR-13
    def edit(self, goal_id):
        user = current_user()
        goal = Goal.get_for_user(goal_id, user.user_id)
        if goal is None:
            flash("That goal was not found.", "error")
            return redirect(url_for("goal.index"))
        if not goal.is_active:
            flash(f"This goal is {goal.status}, so it cannot be changed. Reactivate it first.", "error")
            return redirect(url_for("goal.index"))
        if request.method == "GET":
            return GoalView.goal_form(title="Edit goal", form={
                "goal_type": goal.goal_type, "target_value": self._number_text(goal.target_value),
                "start_date": goal.start_date, "target_date": goal.target_date})
        clean, errors = self._validate(request.form)
        if errors:
            return GoalView.goal_form(title="Edit goal", errors=errors, form=request.form), 400
        goal.goal_type, goal.target_value = clean["goal_type"], clean["target_value"]
        goal.start_date, goal.target_date = clean["start_date"], clean["target_date"]
        try:
            goal.save()
        except OSError:
            errors = ["The goal could not be updated. Your previous values were kept."]
            return GoalView.goal_form(title="Edit goal", errors=errors, form=request.form), 500
        flash("Goal updated.", "success")
        return redirect(url_for("goal.index"))

    def change_status(self, goal_id):
        """Mark a goal completed or discontinued, or bring it back to active."""
        user = current_user()
        goal = Goal.get_for_user(goal_id, user.user_id)
        if goal is None:
            flash("That goal was not found.", "error")
            return redirect(url_for("goal.index"))
        wanted = (request.form.get("status") or "").strip().lower()
        if wanted not in Goal.STATUSES:
            flash("Choose a valid goal status.", "error")
            return redirect(url_for("goal.index"))
        allowed = self._allowed_transitions(goal.status)
        if wanted not in allowed:
            flash(f"A {goal.status} goal cannot be marked as {wanted}. "
                  f"You can only mark it as {' or '.join(allowed)}.", "error")
            return redirect(url_for("goal.index"))
        try:
            goal.set_status(wanted)
        except (OSError, ValueError):
            flash("The goal could not be updated. Please try again.", "error")
            return redirect(url_for("goal.index"))
        flash({"completed": "Goal marked as completed.",
               "discontinued": "Goal discontinued. Your workouts and meals are unchanged.",
               "active": "Goal reactivated."}[wanted], "success")
        return redirect(url_for("goal.index"))

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _allowed_transitions(status):
        """Only an active goal can be closed, and only a closed goal can be reopened."""
        if status == "active":
            return ["completed", "discontinued"]
        return ["active"]

    @staticmethod
    def _progress(goal):
        try:
            return goal.progress()
        except OSError:
            return None

    @staticmethod
    def _number_text(value):
        if value is None:
            return ""
        return int(value) if float(value).is_integer() else value

    def _validate(self, form):
        errors = []
        clean = {}

        goal_type = (form.get("goal_type") or "").strip().lower()
        if not goal_type:
            errors.append("Choose a goal type.")
        elif goal_type not in Goal.TYPES:
            errors.append("That goal type is not supported. Available goal types: "
                          + ", ".join(Goal.TYPES[type_name]["label"] for type_name in Goal.TYPES) + ".")
        clean["goal_type"] = goal_type

        rules = Goal.TYPES.get(goal_type, {})
        target, error = parse_number(form.get("target_value"),
                                     rules.get("minimum"), rules.get("maximum"), label="Target value")
        if error:
            errors.append(error)
        elif target is not None:
            target = round(target, 1)
            target = int(target) if float(target).is_integer() else target
        clean["target_value"] = target

        start_text = (form.get("start_date") or "").strip()
        if not start_text:
            start = date.today()
            clean["start_date"] = start.isoformat()
        else:
            start, error = parse_date(start_text, allow_future=True, label="Start date")
            if error:
                errors.append(error)
                start = None
            clean["start_date"] = start.isoformat() if start else ""

        target_text = (form.get("target_date") or "").strip()
        if not target_text:
            clean["target_date"] = Goal.default_target_date(start) if start else ""
        else:
            finish, error = parse_date(target_text, allow_future=True, label="Target date")
            if error:
                errors.append(error)
            elif start and finish <= start:
                errors.append("Target date must be after the start date.")
            clean["target_date"] = finish.isoformat() if finish and not error else ""
        return clean, errors


def register(app):
    controller = GoalController()
    blueprint = Blueprint("goal", __name__)
    blueprint.add_url_rule("/goals", "index", login_required(controller.index))
    blueprint.add_url_rule("/goals/new", "create", login_required(controller.create), methods=["GET", "POST"])
    blueprint.add_url_rule("/goals/<int:goal_id>/edit", "edit", login_required(controller.edit),
                           methods=["GET", "POST"])
    blueprint.add_url_rule("/goals/<int:goal_id>/status", "change_status",
                           login_required(controller.change_status), methods=["POST"])
    app.register_blueprint(blueprint)
    app.config["NAV"].append((40, "Goals", "goal.index"))
