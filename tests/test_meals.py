from datetime import date, timedelta

from models.food_item import FoodItem
from models.meal import Meal

TODAY = date.today().isoformat()


def meal_data(date_value=TODAY, meal_type="breakfast", items=None):
    items = items if items is not None else [("Oats", "1", "1 bowl", "300"), ("Banana", "2", "1 medium", "180")]
    return {
        "date": date_value, "meal_type": meal_type,
        "item_name": [i[0] for i in items], "quantity": [i[1] for i in items],
        "serving": [i[2] for i in items], "calories": [i[3] for i in items],
    }


def test_record_meal_with_several_food_items(logged_in):
    response = logged_in.post("/meals/new", data=meal_data())
    assert response.status_code == 302
    meals = Meal.for_user_on(1, TODAY)
    assert len(meals) == 1 and len(meals[0].items()) == 2 and meals[0].total() == 480


def test_empty_rows_are_ignored(logged_in):
    items = [("Oats", "1", "bowl", "300"), ("", "", "", ""), ("", "", "", "")]
    assert logged_in.post("/meals/new", data=meal_data(items=items)).status_code == 302
    assert len(Meal.for_user_on(1, TODAY)[0].items()) == 1


def test_meal_without_valid_items_is_not_saved(logged_in):
    response = logged_in.post("/meals/new", data=meal_data(items=[("", "", "", "")]))
    assert response.status_code == 400
    assert "Add at least one food item" in response.get_data(as_text=True)
    assert Meal.for_user_on(1, TODAY) == []


def test_invalid_quantity_and_calories_are_rejected(logged_in):
    items = [("Rice", "-1", "cup", "200"), ("Egg", "1", "piece", "-70"), ("", "2", "", "50")]
    response = logged_in.post("/meals/new", data=meal_data(items=items))
    page = response.get_data(as_text=True)
    assert response.status_code == 400
    assert "Food item 1 needs a quantity greater than 0." in page
    assert "Food item 2 needs calories of 0 or more." in page
    assert "Food item 3 needs a name." in page
    assert Meal.for_user_on(1, TODAY) == []


def test_missing_date_and_type_are_requested(logged_in):
    data = meal_data(date_value="", meal_type="brunch")
    page = logged_in.post("/meals/new", data=data).get_data(as_text=True)
    assert "Meal date is required." in page and "Choose a meal type" in page


def test_daily_total_adds_all_meals_of_the_date(logged_in):
    logged_in.post("/meals/new", data=meal_data())
    logged_in.post("/meals/new", data=meal_data(meal_type="lunch", items=[("Chicken", "1", "plate", "520")]))
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    logged_in.post("/meals/new", data=meal_data(date_value=yesterday, items=[("Pizza", "1", "slice", "900")]))
    assert Meal.daily_total(1, TODAY) == (1000, 0)
    page = logged_in.get("/meals").get_data(as_text=True)
    assert "Total for " + TODAY + ": 1000 kcal" in page
    assert "Total for " + yesterday + ": 900 kcal" in logged_in.get(f"/meals?date={yesterday}").get_data(as_text=True)


def test_empty_day_shows_zero_and_a_message(logged_in):
    page = logged_in.get("/meals").get_data(as_text=True)
    assert ": 0 kcal" in page and "No meals have been recorded for this date." in page


def test_invalid_calories_in_stored_data_are_left_out_and_reported(logged_in):
    logged_in.post("/meals/new", data=meal_data(items=[("Oats", "1", "bowl", "300")]))
    FoodItem.create(1, "Mystery", "1", "plate", "n/a")  # damaged value, e.g. edited by hand in the CSV file
    assert Meal.daily_total(1, TODAY) == (300, 1)
    page = logged_in.get("/meals").get_data(as_text=True)
    assert "300 kcal" in page and "left out of the total" in page


def test_edit_meal_replaces_items_and_updates_the_total(logged_in):
    logged_in.post("/meals/new", data=meal_data())
    assert 'value="Oats"' in logged_in.get("/meals/1/edit").get_data(as_text=True)
    response = logged_in.post("/meals/1/edit", data=meal_data(meal_type="lunch", items=[("Soup", "1", "bowl", "150")]))
    assert response.status_code == 302
    meal = Meal.for_user_on(1, TODAY)[0]
    assert meal.meal_type == "lunch" and [i.name for i in meal.items()] == ["Soup"] and meal.total() == 150


def test_edit_with_invalid_data_keeps_the_old_meal(logged_in):
    logged_in.post("/meals/new", data=meal_data())
    response = logged_in.post("/meals/1/edit", data=meal_data(items=[("Oats", "0", "bowl", "300")]))
    assert response.status_code == 400
    assert Meal.for_user_on(1, TODAY)[0].total() == 480


def test_remove_one_food_item_updates_the_total(logged_in):
    logged_in.post("/meals/new", data=meal_data())
    logged_in.post("/meals/1/items/1/delete")
    assert Meal.for_user_on(1, TODAY)[0].total() == 180


def test_removing_the_last_item_removes_the_meal(logged_in):
    logged_in.post("/meals/new", data=meal_data(items=[("Oats", "1", "bowl", "300")]))
    logged_in.post("/meals/1/items/1/delete")
    assert Meal.for_user_on(1, TODAY) == []


def test_delete_meal_asks_for_confirmation_and_removes_items(logged_in):
    logged_in.post("/meals/new", data=meal_data())
    assert "Delete this meal?" in logged_in.get("/meals/1/delete").get_data(as_text=True)
    assert len(Meal.for_user_on(1, TODAY)) == 1
    logged_in.post("/meals/1/delete")
    assert Meal.for_user_on(1, TODAY) == [] and FoodItem.for_meal(1) == []


def test_meals_of_other_users_are_private(client, auth):
    auth.register_and_login()
    client.post("/meals/new", data=meal_data(items=[("Secret Cake", "1", "slice", "500")]))
    client.post("/logout")
    auth.register_and_login(name="Other", email="other@example.com")
    assert "Secret Cake" not in client.get("/meals").get_data(as_text=True)
    for path in ("/meals/1/edit", "/meals/1/delete"):
        page = client.post(path, data=meal_data(), follow_redirects=True).get_data(as_text=True)
        assert "That meal was not found." in page
    response = client.post("/meals/1/items/1/delete", follow_redirects=True)
    assert "That food item was not found." in response.get_data(as_text=True)
    assert len(Meal.for_user_on(1, TODAY)) == 1


def test_meal_pages_require_login(client):
    for path in ("/meals", "/meals/new", "/meals/1/edit", "/meals/1/delete"):
        response = client.get(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]
