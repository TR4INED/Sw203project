"""RoutineController: create, edit and delete workout routines (FR-16, FR-17)."""
from itertools import zip_longest

from flask import Blueprint, flash, redirect, request, url_for

from controllers.auth_utils import current_user, login_required
from controllers.form_utils import parse_number
from models.routine import Routine
from models.routine_exercise import RoutineExercise
from views.routine_view import RoutineView


class RoutineController:
    # ---------------------------------------------------------------- FR-16
    def index(self):
        user = current_user()
        try:
            routines = Routine.for_user(user.user_id)
            items = [{"routine": routine, "exercises": routine.exercises()} for routine in routines]
        except OSError:
            flash("Your routines are temporarily unavailable. Please try again later.", "error")
            items = []
        return RoutineView.list_page(items)

    def detail(self, routine_id):
        user = current_user()
        routine = Routine.get_for_user(routine_id, user.user_id)
        if routine is None:
            flash("That routine was not found.", "error")
            return redirect(url_for("routine.index"))
        return RoutineView.detail_page(routine, routine.exercises())

    def create(self):
        if request.method == "GET":
            return RoutineView.form_page(rows=self._blank_rows())
        user = current_user()
        clean, exercises, errors = self._parse(request.form)
        if errors:
            return RoutineView.form_page(errors=errors, form=request.form,
                                         rows=self._rows_from_form(request.form)), 400
        routine = None
        try:
            routine = Routine.create(user.user_id, clean["title"], clean["description"], exercises)
        except OSError:
            if routine is not None:  # never leave an incomplete routine behind
                routine.delete()
            errors = ["The routine could not be saved. Please try again."]
            return RoutineView.form_page(errors=errors, form=request.form,
                                         rows=self._rows_from_form(request.form)), 500
        flash("Routine saved.", "success")
        return redirect(url_for("routine.detail", routine_id=routine.routine_id))

    # ---------------------------------------------------------------- FR-17
    def edit(self, routine_id):
        user = current_user()
        routine = Routine.get_for_user(routine_id, user.user_id)
        if routine is None:
            flash("That routine was not found.", "error")
            return redirect(url_for("routine.index"))
        if request.method == "GET":
            rows = [{"name": e.name, "sets": "" if e.sets is None else e.sets,
                     "reps": "" if e.reps is None else e.reps,
                     "minutes": "" if e.minutes is None else e.minutes} for e in routine.exercises()]
            return RoutineView.form_page(title="Edit routine", form={
                "title": routine.title, "description": routine.description}, rows=rows)
        clean, exercises, errors = self._parse(request.form)
        if errors:
            return RoutineView.form_page(title="Edit routine", errors=errors, form=request.form,
                                         rows=self._rows_from_form(request.form)), 400
        old_exercises = [{"name": e.name, "sets": e.sets, "reps": e.reps, "minutes": e.minutes}
                         for e in routine.exercises()]
        try:
            routine.title, routine.description = clean["title"], clean["description"]
            routine.save()
            RoutineExercise.replace_for_routine(routine.routine_id, exercises)
        except OSError:
            RoutineExercise.replace_for_routine(routine.routine_id, old_exercises)  # restore the last saved list
            errors = ["The routine could not be updated. Your previous version was kept."]
            return RoutineView.form_page(title="Edit routine", errors=errors, form=request.form,
                                         rows=self._rows_from_form(request.form)), 500
        flash("Routine updated.", "success")
        return redirect(url_for("routine.detail", routine_id=routine.routine_id))

    def delete(self, routine_id):
        user = current_user()
        routine = Routine.get_for_user(routine_id, user.user_id)
        if routine is None:
            flash("That routine was not found.", "error")
            return redirect(url_for("routine.index"))
        if request.method == "GET":
            return RoutineView.confirm_delete_page(routine, routine.exercises())
        try:
            routine.delete()
        except OSError:
            flash("The routine could not be deleted. Please try again.", "error")
            return redirect(url_for("routine.detail", routine_id=routine_id))
        flash("Routine deleted. Copies saved by other users are not affected.", "success")
        return redirect(url_for("routine.index"))

    # ------------------------------------------------------------ helpers
    def _blank_rows(self, count=3):
        return [{"name": "", "sets": "", "reps": "", "minutes": ""} for _ in range(count)]

    def _rows_from_form(self, form):
        rows = zip_longest(form.getlist("exercise_name"), form.getlist("sets"),
                           form.getlist("reps"), form.getlist("minutes"), fillvalue="")
        return [{"name": name, "sets": sets, "reps": reps, "minutes": minutes}
                for name, sets, reps, minutes in rows]

    def _parse(self, form):
        """Validate the routine form. Returns (routine fields, exercises, error messages)."""
        errors = []
        title = (form.get("title") or "").strip()
        if not title:
            errors.append("Routine title is required.")
        elif len(title) > Routine.TITLE_MAX:
            errors.append(f"Routine title must be at most {Routine.TITLE_MAX} characters.")
        description = (form.get("description") or "").strip()
        if len(description) > Routine.DESCRIPTION_MAX:
            errors.append(f"Description must be at most {Routine.DESCRIPTION_MAX} characters.")

        exercises = []
        for position, row in enumerate(self._rows_from_form(form), start=1):
            name, sets_text, reps_text, minutes_text = (row[key].strip()
                                                        for key in ("name", "sets", "reps", "minutes"))
            if not (name or sets_text or reps_text or minutes_text):
                continue  # an empty row is ignored
            row_errors = []
            if not name:
                row_errors.append("a name")
            elif len(name) > 60:
                row_errors.append("a name of at most 60 characters")
            sets = reps = minutes = None
            if sets_text:
                sets, error = parse_number(sets_text, 1, 50, integer=True, label="Sets")
                if error:
                    row_errors.append("sets from 1 to 50")
            if reps_text:
                reps, error = parse_number(reps_text, 1, 1000, integer=True, label="Repetitions")
                if error:
                    row_errors.append("repetitions from 1 to 1000")
            if minutes_text:
                minutes, error = parse_number(minutes_text, 1, 600, integer=True, label="Minutes")
                if error:
                    row_errors.append("minutes from 1 to 600")
            if not row_errors and reps is None and minutes is None:
                row_errors.append("repetitions or minutes")
            if row_errors:
                errors.append(f"Exercise {position} needs " + ", ".join(row_errors) + ".")
            else:
                exercises.append({"name": name, "sets": sets, "reps": reps, "minutes": minutes})
        if not exercises and not errors:
            errors.append("Add at least one exercise with a name and repetitions or minutes.")
        return {"title": title, "description": description}, exercises, errors


def register(app):
    controller = RoutineController()
    blueprint = Blueprint("routine", __name__)
    blueprint.add_url_rule("/routines", "index", login_required(controller.index))
    blueprint.add_url_rule("/routines/new", "create", login_required(controller.create), methods=["GET", "POST"])
    blueprint.add_url_rule("/routines/<int:routine_id>", "detail", login_required(controller.detail))
    blueprint.add_url_rule("/routines/<int:routine_id>/edit", "edit", login_required(controller.edit),
                           methods=["GET", "POST"])
    blueprint.add_url_rule("/routines/<int:routine_id>/delete", "delete", login_required(controller.delete),
                           methods=["GET", "POST"])
    app.register_blueprint(blueprint)
    app.config["NAV"].append((25, "Routines", "routine.index"))
