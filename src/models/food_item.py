"""FoodItem: one food inside a meal.

The record lives in food_items.csv, but this class never touches the file: it asks the
repository for it.
"""


def _repositories():
    from repositories import current
    return current()


class FoodItem:
    def __init__(self, item_id, meal_id, name, quantity, serving, calories):
        self.item_id = item_id
        self.meal_id = meal_id
        self.name = name
        self.quantity = quantity
        self.serving = serving
        self.calories = calories  # text as stored; use calories_value for the number

    # -------------------------------------------------------------- queries
    @classmethod
    def create(cls, meal_id, name, quantity, serving, calories):
        return _repositories().food_items.add(meal_id, name, quantity, serving, calories)

    @classmethod
    def for_meal(cls, meal_id):
        return _repositories().food_items.for_meal(meal_id)

    @classmethod
    def get(cls, item_id):
        return _repositories().food_items.get(item_id)

    @classmethod
    def delete_for_meal(cls, meal_id):
        return _repositories().food_items.delete_for_meal(meal_id)

    # ------------------------------------------------------------ behaviour
    def delete(self):
        _repositories().food_items.delete(self.item_id)

    @property
    def calories_value(self):
        """The calories as a number, or None if the stored value is missing or invalid."""
        try:
            value = float(self.calories)
        except (TypeError, ValueError):
            return None
        return value if value >= 0 else None
