"""FoodItemRepository: every read and write of food_items.csv."""
from models.food_item import FoodItem

from .base import CsvRepository, to_int
from .csv_store import TableSpec


class FoodItemRepository(CsvRepository):
    table = TableSpec(
        "food_items.csv",
        ["itemId", "mealId", "name", "quantity", "serving", "calories"],
        "itemId",
    )

    # ------------------------------------------------------------- queries
    def get(self, item_id):
        rows = self._find(itemId=item_id)
        return self._to_entity(rows[0]) if rows else None

    def for_meal(self, meal_id):
        return [self._to_entity(row) for row in self._find(mealId=meal_id)]

    # -------------------------------------------------------------- writes
    def add(self, meal_id, name, quantity, serving, calories):
        row = {"mealId": meal_id, "name": name, "quantity": quantity,
               "serving": serving, "calories": calories}
        return self.get(self._add(row))

    def delete_for_meal(self, meal_id):
        """Remove every food item of a meal. Returns how many were removed."""
        return self._delete_where("mealId", meal_id)

    def delete(self, item_id):
        return self._delete(item_id)

    # ------------------------------------------------------------- mapping
    @staticmethod
    def _to_entity(row):
        return FoodItem(to_int(row["itemId"]), to_int(row["mealId"]), row.get("name", ""),
                        row.get("quantity", ""), row.get("serving", ""), row.get("calories", ""))
