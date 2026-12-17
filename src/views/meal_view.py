"""MealView: the pages for logging and reviewing meals."""
from datetime import date

from flask import render_template

from models.meal import Meal


class MealView:
    @staticmethod
    def meal_form(title="Record a meal", errors=None, form=None, rows=None):
        rows = list(rows or [])
        while len(rows) < 3:  # always show at least three empty food rows
            rows.append({"name": "", "quantity": "", "serving": "", "calories": ""})
        return render_template(
            "meals/form.html", title=title, errors=errors or [], form=form or {}, rows=rows,
            meal_types=Meal.MEAL_TYPES, today=date.today().isoformat(),
        )

    @staticmethod
    def meal_list_page(day, meals, total, skipped, target=None):
        """meals is a list of (meal, items, meal_total). total is None if it is unavailable.

        target is the daily calorie target status (FR-11), or None when no target is set.
        """
        return render_template("meals/list.html", day=day, meals=meals, total=total, skipped=skipped,
                                target=target, today=date.today().isoformat())

    @staticmethod
    def confirm_delete_page(meal, items):
        return render_template("meals/confirm_delete.html", meal=meal, items=items)
