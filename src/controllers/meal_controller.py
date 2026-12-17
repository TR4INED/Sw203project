"""MealController: record and manage meals and food items, and the daily calorie total (FR-08 to FR-10)."""
from datetime import date
from itertools import zip_longest

from flask import Blueprint, flash, redirect, request, url_for

from controllers.auth_utils import current_user, login_required
from controllers.form_utils import parse_date, parse_number
from models.food_item import FoodItem
from models.meal import Meal
from views.meal_view import MealView


class MealController:
    # ---------------------------------------------------------------- FR-09 / FR-10
    def view_meals(self):
        user = current_user()
        day = date.today().isoformat()
        requested = request.args.get("date")
        if requested:
            parsed, error = parse_date(requested, allow_future=True)
            if error:
                flash(error, "error")
            else:
                day = parsed.isoformat()
        try:
            meals = [(meal, meal.items(), meal.total()) for meal in Meal.for_user_on(user.user_id, day)]
            total, skipped = self.daily_intake(user.user_id, day)
        except OSError:
            flash("Your meal records are temporarily unavailable. The total cannot be shown right now.", "error")
            return MealView.meal_list_page(day, [], None, 0, self._target_status(user, None))
        if skipped:
            flash(f"{skipped} food item(s) were left out of the total because their calories are missing or invalid.",
                    "info")
        return MealView.meal_list_page(day, meals, total, skipped, self._target_status(user, total))

    def daily_intake(self, user_id, day):
        """FR-10: the total calories of all valid food items on a date."""
        return Meal.daily_total(user_id, day)

    # ---------------------------------------------------------------- FR-11
    def set_target(self):
        """Save the daily calorie target that intake is compared with (FR-11)."""
        user = current_user()
        day = (request.form.get("date") or "").strip()
        target, error = parse_number(request.form.get("calorie_target"), 500, 10000,
                                     integer=True, label="Daily calorie target")
        if error:
            flash(error, "error")
            return redirect(url_for("meal.view_meals", date=day or None))
        try:
            user.update_profile(calorie_target=target)
        except OSError:
            flash("The calorie target could not be saved. Your previous target was kept.", "error")
            return redirect(url_for("meal.view_meals", date=day or None))
        flash(f"Daily calorie target set to {target} kcal.", "success")
        return redirect(url_for("meal.view_meals", date=day or None))

    def _target_status(self, user, total):
        """The target and how the day compares with it, or None when no target is set (FR-11)."""
        if user.calorie_target is None:
            return None
        status = {"target": user.calorie_target, "intake": total, "remaining": None, "exceeded": None}
        if total is not None:
            status["remaining"] = max(user.calorie_target - total, 0)
            status["exceeded"] = max(total - user.calorie_target, 0)
        return status

    # ---------------------------------------------------------------- FR-08
    def add_meal(self):
        if request.method == "GET":
            return MealView.meal_form(form={"date": date.today().isoformat(), "meal_type": "breakfast"})
        user = current_user()
        clean, items, errors = self._parse_form(request.form)
        if errors:
            return MealView.meal_form(errors=errors, form=request.form, rows=self._rows_from_form(request.form)), 400
        meal = None
        try:
            meal = Meal.create(user.user_id, clean["date"], clean["meal_type"])
            for item in items:
                FoodItem.create(meal.meal_id, item["name"], item["quantity"], item["serving"], item["calories"])
        except OSError:
            if meal is not None:  # never leave an incomplete meal behind
                meal.delete()
            errors = ["The meal could not be saved. Please try again."]
            return MealView.meal_form(errors=errors, form=request.form, rows=self._rows_from_form(request.form)), 500
        flash("Meal saved.", "success")
        return redirect(url_for("meal.view_meals", date=clean["date"]))

    # ---------------------------------------------------------------- FR-09
    def edit_meal(self, meal_id):
        user = current_user()
        meal = Meal.get_for_user(meal_id, user.user_id)
        if meal is None:
            flash("That meal was not found.", "error")
            return redirect(url_for("meal.view_meals"))
        if request.method == "GET":
            rows = [{"name": i.name, "quantity": i.quantity, "serving": i.serving, "calories": i.calories}
                    for i in meal.items()]
            form = {"date": meal.date, "meal_type": meal.meal_type}
            return MealView.meal_form(title="Edit meal", form=form, rows=rows)
        clean, items, errors = self._parse_form(request.form)
        if errors:
            return MealView.meal_form(title="Edit meal", errors=errors, form=request.form,
                                        rows=self._rows_from_form(request.form)), 400
        old_items = meal.items()
        try:
            meal.date, meal.meal_type = clean["date"], clean["meal_type"]
            meal.save()
            FoodItem.delete_for_meal(meal.meal_id)
            for item in items:
                FoodItem.create(meal.meal_id, item["name"], item["quantity"], item["serving"], item["calories"])
        except OSError:
            FoodItem.delete_for_meal(meal.meal_id)  # restore the last saved items
            for old in old_items:
                FoodItem.create(meal.meal_id, old.name, old.quantity, old.serving, old.calories)
            errors = ["The meal could not be updated. Your previous data was kept."]
            return MealView.meal_form(title="Edit meal", errors=errors, form=request.form,
                                        rows=self._rows_from_form(request.form)), 500
        flash("Meal updated.", "success")
        return redirect(url_for("meal.view_meals", date=clean["date"]))

    def delete_meal(self, meal_id):
        user = current_user()
        meal = Meal.get_for_user(meal_id, user.user_id)
        if meal is None:
            flash("That meal was not found.", "error")
            return redirect(url_for("meal.view_meals"))
        if request.method == "GET":
            return MealView.confirm_delete_page(meal, meal.items())
        try:
            meal.delete()
        except OSError:
            flash("The meal could not be deleted. Please try again.", "error")
            return redirect(url_for("meal.view_meals", date=meal.date))
        flash("Meal deleted.", "success")
        return redirect(url_for("meal.view_meals", date=meal.date))

    def delete_item(self, meal_id, item_id):
        """Remove one food item. A meal left with no items is removed too."""
        user = current_user()
        meal = Meal.get_for_user(meal_id, user.user_id)
        item = FoodItem.get(item_id)
        if meal is None or item is None or item.meal_id != meal.meal_id:
            flash("That food item was not found.", "error")
            return redirect(url_for("meal.view_meals"))
        try:
            item.delete()
            if not meal.items():
                meal.delete()
                flash("The last food item was removed, so the meal was removed too.", "info")
            else:
                flash("Food item removed.", "success")
        except OSError:
            flash("The food item could not be removed. Please try again.", "error")
        return redirect(url_for("meal.view_meals", date=meal.date))

    # ------------------------------------------------------------ helpers
    def _rows_from_form(self, form):
        rows = zip_longest(form.getlist("item_name"), form.getlist("quantity"),
                            form.getlist("serving"), form.getlist("calories"), fillvalue="")
        return [{"name": n, "quantity": q, "serving": s, "calories": c} for n, q, s, c in rows]

    def _parse_form(self, form):
        """Validate the meal form. Returns (meal fields, valid items, error messages)."""
        errors = []
        meal_date, error = parse_date(form.get("date"), label="Meal date")
        if error:
            errors.append(error)
        meal_type = (form.get("meal_type") or "").strip().lower()
        if meal_type not in Meal.MEAL_TYPES:
            errors.append("Choose a meal type: breakfast, lunch, dinner, or snack.")

        items = []
        for position, row in enumerate(self._rows_from_form(form), start=1):
            name, quantity, serving, calories = (row[k].strip() for k in ("name", "quantity", "serving", "calories"))
            if not (name or quantity or serving or calories):
                continue  # an empty row is ignored
            row_errors = []
            if not name:
                row_errors.append("a name")
            quantity_value, error = parse_number(quantity, label="Quantity")
            if error or quantity_value <= 0:
                row_errors.append("a quantity greater than 0")
            calories_value, error = parse_number(calories, minimum=0, label="Calories")
            if error:
                row_errors.append("calories of 0 or more")
            if row_errors:
                errors.append(f"Food item {position} needs " + ", ".join(row_errors) + ".")
            else:
                items.append({"name": name, "quantity": quantity_value, "serving": serving,
                                "calories": int(round(calories_value))})
        if not items and not errors:
            errors.append("Add at least one food item with a name, quantity, and calories.")
        clean = {"date": meal_date.isoformat() if meal_date else "", "meal_type": meal_type}
        return clean, items, errors


def register(app):
    controller = MealController()
    blueprint = Blueprint("meal", __name__)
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
    app.config["NAV"].append((30, "Meals", "meal.view_meals"))
