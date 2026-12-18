"""Meal: one logged meal. Its food items have their own record file.

The records live in meals.csv and food_items.csv, but this class never touches the
files: it asks the repositories for them.
"""


def _repositories():
    from repositories import current
    return current()


class Meal:
    MEAL_TYPES = ("breakfast", "lunch", "dinner", "snack")

    def __init__(self, meal_id, user_id, date, meal_type):
        self.meal_id = meal_id
        self.user_id = user_id
        self.date = date
        self.meal_type = meal_type

    # -------------------------------------------------------------- queries
    @classmethod
    def create(cls, user_id, date, meal_type):
        return _repositories().meals.add(user_id, date, meal_type)

    @classmethod
    def get_for_user(cls, meal_id, user_id):
        """Return the meal only if it exists and belongs to the user."""
        return _repositories().meals.get_for_user(meal_id, user_id)

    @classmethod
    def for_user_on(cls, user_id, date):
        return _repositories().meals.for_user_on(user_id, date)

    @classmethod
    def for_user(cls, user_id):
        """Every meal of the user, oldest first."""
        return _repositories().meals.for_user(user_id)

    @classmethod
    def daily_total(cls, user_id, date):
        """Total calories of all meals on a date: returns (total, skipped_item_count)."""
        from services.nutrition import daily_total
        return daily_total(user_id, date)

    # ------------------------------------------------------------ behaviour
    def items(self):
        return _repositories().food_items.for_meal(self.meal_id)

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
        if not _repositories().meals.save(self):
            raise OSError("The meal no longer exists.")

    def delete(self):
        _repositories().food_items.delete_for_meal(self.meal_id)
        _repositories().meals.delete(self.meal_id)
