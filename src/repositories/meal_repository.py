"""MealRepository: every read and write of meals.csv (the food items have their own repository)."""
from models.meal import Meal

from .base import CsvRepository, to_int
from .csv_store import TableSpec


class MealRepository(CsvRepository):
    table = TableSpec("meals.csv", ["mealId", "userId", "date", "mealType"], "mealId")

    # ------------------------------------------------------------- queries
    def get(self, meal_id):
        rows = self._find(mealId=meal_id)
        return self._to_entity(rows[0]) if rows else None

    def get_for_user(self, meal_id, user_id):
        """The meal only if it exists and belongs to the user."""
        rows = self._find(mealId=meal_id, userId=user_id)
        return self._to_entity(rows[0]) if rows else None

    def for_user_on(self, user_id, date):
        """The user's meals on a date, in the order they were recorded."""
        meals = [self._to_entity(row) for row in self._find(userId=user_id, date=date)]
        return sorted(meals, key=lambda meal: meal.meal_id)

    def for_user(self, user_id):
        """Every meal of the user, in the order they were recorded."""
        return [self._to_entity(row) for row in self._find(userId=user_id)]

    # -------------------------------------------------------------- writes
    def add(self, user_id, date, meal_type):
        return self.get(self._add({"userId": user_id, "date": date, "mealType": meal_type}))

    def save(self, meal):
        return self._update(meal.meal_id, {"date": meal.date, "mealType": meal.meal_type})

    def delete(self, meal_id):
        return self._delete(meal_id)

    # ------------------------------------------------------------- mapping
    @staticmethod
    def _to_entity(row):
        return Meal(to_int(row["mealId"]), to_int(row["userId"]), row.get("date", ""),
                    row.get("mealType", ""))
