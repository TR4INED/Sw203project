"""FoodItem model: one food inside a meal (stored in food_items.csv)."""
from .csv_store import TableSpec, store


class FoodItem:
    TABLE = TableSpec(
        "food_items.csv",
        ["itemId", "mealId", "name", "quantity", "serving", "calories"],
        "itemId",
    )

    def __init__(self, item_id, meal_id, name, quantity, serving, calories):
        self.item_id = item_id
        self.meal_id = meal_id
        self.name = name
        self.quantity = quantity
        self.serving = serving
        self.calories = calories  # text as stored; use calories_value for the number

    @classmethod
    def from_row(cls, row):
        return cls(int(row["itemId"]), int(row["mealId"]), row.get("name", ""),
                    row.get("quantity", ""), row.get("serving", ""), row.get("calories", ""))

    @classmethod
    def create(cls, meal_id, name, quantity, serving, calories):
        row = {"mealId": meal_id, "name": name, "quantity": quantity,
                "serving": serving, "calories": calories}
        item_id = store.append(cls.TABLE, row)
        return cls(item_id, meal_id, name, quantity, serving, calories)

    @classmethod
    def for_meal(cls, meal_id):
        return [cls.from_row(row) for row in store.find(cls.TABLE, mealId=meal_id)]

    @classmethod
    def get(cls, item_id):
        rows = store.find(cls.TABLE, itemId=item_id)
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def delete_for_meal(cls, meal_id):
        return store.delete_where(cls.TABLE, "mealId", meal_id)

    def delete(self):
        store.delete(self.TABLE, self.item_id)

    @property
    def calories_value(self):
        """The calories as a number, or None if the stored value is missing or invalid."""
        try:
            value = float(self.calories)
        except (TypeError, ValueError):
            return None
        return value if value >= 0 else None
