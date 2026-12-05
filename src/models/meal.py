"""Meal model: one logged meal (stored in meals.csv). Its food items are in food_items.csv."""
from .csv_store import TableSpec, store
from .food_item import FoodItem


class Meal:
    TABLE = TableSpec("meals.csv", ["mealId", "userId", "date", "mealType"], "mealId")
    MEAL_TYPES = ("breakfast", "lunch", "dinner", "snack")

    def __init__(self, meal_id, user_id, date, meal_type):
        self.meal_id = meal_id
        self.user_id = user_id
        self.date = date
        self.meal_type = meal_type

    @classmethod
    def from_row(cls, row):
        return cls(int(row["mealId"]), int(row["userId"]), row.get("date", ""), row.get("mealType", ""))

    @classmethod
    def create(cls, user_id, date, meal_type):
        meal_id = store.append(cls.TABLE, {"userId": user_id, "date": date, "mealType": meal_type})
        return cls(meal_id, user_id, date, meal_type)

    @classmethod
    def get_for_user(cls, meal_id, user_id):
        """Return the meal only if it exists and belongs to the user."""
        rows = store.find(cls.TABLE, mealId=meal_id, userId=user_id)
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def for_user_on(cls, user_id, date):
        meals = [cls.from_row(row) for row in store.find(cls.TABLE, userId=user_id, date=date)]
        return sorted(meals, key=lambda m: m.meal_id)

    @classmethod
    def daily_total(cls, user_id, date):
        """Total calories of all meals on a date: returns (total, skipped_item_count)."""
        total, skipped = 0, 0
        for meal in cls.for_user_on(user_id, date):
            meal_total, meal_skipped = meal.total_and_skipped()
            total += meal_total
            skipped += meal_skipped
        return total, skipped

    def items(self):
        return FoodItem.for_meal(self.meal_id)

    def total_and_skipped(self):
        """Sum the calories of the items. Items with missing or invalid calories are skipped."""
        total, skipped = 0.0, 0
        for item in self.items():
            value = item.calories_value
            if value is None:
                skipped += 1
            else:
                total += value
        return int(round(total)), skipped

    def total(self):
        return self.total_and_skipped()[0]

    def save(self):
        changes = {"date": self.date, "mealType": self.meal_type}
        if not store.update(self.TABLE, self.meal_id, changes):
            raise OSError("The meal no longer exists.")

    def delete(self):
        FoodItem.delete_for_meal(self.meal_id)
        store.delete(self.TABLE, self.meal_id)
