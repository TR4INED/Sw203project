"""Integration: every meals route, driven through the test client."""
from datetime import date

from models.food_item import FoodItem
from models.meal import Meal
from models.user import User

TODAY = date.today().isoformat()
FORM = {"date": TODAY, "meal_type": "lunch",
        "item_name": ["Rice", "Chicken"], "quantity": ["1.5", "2"],
        "serving": ["cup", "pieces"], "calories": ["320", "250"]}


def make_meal(user_id=1, day=TODAY, items=1):
    meal = Meal.create(user_id, day, "lunch")
    for index in range(items):
        FoodItem.create(meal.meal_id, "Rice", "1.5", "cup", "320")
    return meal


# --------------------------------------------------------------- route tests
def test_route_meal_view_meals(member, flow):
    flow.get("/meals", expect="Total for")


def test_route_meal_add_meal(member, flow):
    flow.get("/meals/new", expect="Record a meal")
    flow.post("/meals/new", FORM, expect="Meal saved.")
    assert len(Meal.for_user(1)) == 1


def test_route_meal_set_target(member, flow):
    flow.post("/meals/target", {"calorie_target": "2200", "date": TODAY},
              expect="Daily calorie target set to 2200 kcal.")
    assert User.get(1).calorie_target == 2200


def test_route_meal_edit_meal(member, flow):
    meal = make_meal()
    flow.get(f"/meals/{meal.meal_id}/edit", expect="Edit meal")
    flow.post(f"/meals/{meal.meal_id}/edit", dict(FORM, meal_type="dinner"), expect="Meal updated.")
    assert Meal.get_for_user(meal.meal_id, 1).meal_type == "dinner"


def test_route_meal_delete_meal(member, flow):
    meal = make_meal()
    flow.get(f"/meals/{meal.meal_id}/delete", expect="Delete this meal?")
    flow.post(f"/meals/{meal.meal_id}/delete", expect="Meal deleted.")
    assert Meal.get_for_user(meal.meal_id, 1) is None


def test_route_meal_delete_item(member, flow):
    meal = make_meal(items=2)
    item = FoodItem.for_meal(meal.meal_id)[0]
    flow.post(f"/meals/{meal.meal_id}/items/{item.item_id}/delete", expect="Food item removed.")
    assert len(FoodItem.for_meal(meal.meal_id)) == 1


# ---------------------------------------------------------------- main flow
def test_a_meal_is_saved_with_its_items_and_counted_in_the_total(member, flow):
    flow.post("/meals/new", FORM, expect="Meal saved.")
    meal = Meal.for_user(1)[0]
    assert meal.total() == 570
    flow.get(f"/meals?date={TODAY}", expect="570 kcal")


def test_removing_the_last_item_removes_the_meal(member, flow):
    meal = make_meal()
    item = FoodItem.for_meal(meal.meal_id)[0]
    page = flow.post_and_follow(f"/meals/{meal.meal_id}/items/{item.item_id}/delete")
    assert "the meal was removed too" in page
    assert Meal.get_for_user(meal.meal_id, 1) is None


def test_the_daily_target_is_compared_with_the_intake(member, flow):
    User.get(1).update_profile(calorie_target=2200)
    make_meal()
    page = flow.get(f"/meals?date={TODAY}")
    assert "1880 kcal left of your 2200 kcal target" in page


# ---------------------------------------------------------- alternate flows
def test_a_meal_with_no_items_is_refused(member, flow):
    flow.post("/meals/new", {"date": TODAY, "meal_type": "lunch", "item_name": [""],
                             "quantity": [""], "serving": [""], "calories": [""]},
              status=400, expect="Add at least one food item")
    assert Meal.for_user(1) == []


def test_a_bad_item_row_names_the_row_that_is_wrong(member, flow):
    flow.post("/meals/new", {"date": TODAY, "meal_type": "lunch", "item_name": ["Rice", ""],
                             "quantity": ["1", "abc"], "serving": ["cup", ""],
                             "calories": ["320", "100"]},
              status=400, expect="Food item 2 needs a name, a quantity greater than 0.")


def test_an_invalid_date_and_meal_type_are_refused(member, flow):
    flow.post("/meals/new", {"date": "not-a-date", "meal_type": "brunch", "item_name": ["Rice"],
                             "quantity": ["1"], "serving": ["cup"], "calories": ["320"]},
              status=400, expect="Meal date is not valid.")


def test_an_invalid_calorie_target_is_refused(member, flow):
    flow.post("/meals/target", {"calorie_target": "10"}, expect="Daily calorie target must be at least 500.")
    assert User.get(1).calorie_target is None


def test_another_users_meal_cannot_be_touched(member, flow, neighbour):
    theirs = make_meal(user_id=neighbour.user_id)
    flow.post(f"/meals/{theirs.meal_id}/edit", dict(FORM), expect="That meal was not found.")
    flow.post(f"/meals/{theirs.meal_id}/delete", expect="That meal was not found.")
    assert Meal.get_for_user(theirs.meal_id, neighbour.user_id) is not None


def test_a_food_item_of_another_users_meal_cannot_be_removed(member, flow, neighbour):
    theirs = make_meal(user_id=neighbour.user_id)
    item = FoodItem.for_meal(theirs.meal_id)[0]
    flow.post(f"/meals/{theirs.meal_id}/items/{item.item_id}/delete", expect="That food item was not found.")


def test_a_read_failure_on_the_meal_page_is_reported(member, flow, broken):
    broken(Meal, "for_user_on")
    flow.get("/meals", expect="Your meal records are temporarily unavailable.")


def test_a_write_failure_leaves_no_half_saved_meal(member, flow, broken):
    broken(FoodItem, "create")
    flow.post("/meals/new", FORM, status=500, expect="The meal could not be saved.")
    assert Meal.for_user(1) == []


def test_an_update_failure_keeps_the_previous_meal(member, flow, broken):
    meal = make_meal()
    broken(Meal, "save")
    flow.post(f"/meals/{meal.meal_id}/edit", dict(FORM, meal_type="dinner"), status=500,
              expect="Your previous data was kept.")
    assert Meal.get_for_user(meal.meal_id, 1).meal_type == "lunch"
    assert [item.name for item in FoodItem.for_meal(meal.meal_id)] == ["Rice"]


def test_a_second_storage_failure_still_reports_the_first(member, flow, broken):
    meal = make_meal()
    broken(FoodItem, "create")     # the save fails, and so does the attempt to restore
    flow.post(f"/meals/{meal.meal_id}/edit", dict(FORM, meal_type="dinner"), status=500,
              expect="The meal could not be updated. Your previous data was kept.")


def test_a_target_save_failure_is_reported(member, flow, broken):
    broken(User, "update_profile")
    flow.post("/meals/target", {"calorie_target": "2200"}, expect="The calorie target could not be saved.")
    assert User.get(1).calorie_target is None


def test_a_delete_failure_is_reported(member, flow, broken):
    meal = make_meal()
    broken(Meal, "delete")
    flow.post(f"/meals/{meal.meal_id}/delete", expect="The meal could not be deleted.")
    assert Meal.get_for_user(meal.meal_id, 1) is not None
