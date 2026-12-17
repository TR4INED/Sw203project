from datetime import date

from models.food_item import FoodItem
from models.meal import Meal
from models.user import User

TODAY = date.today().isoformat()


def add_meal(calories, day=TODAY):
    meal = Meal.create(1, day, "breakfast")
    FoodItem.create(meal.meal_id, "Oats", 1, "bowl", str(calories))
    return meal


def set_target(value):
    return User.get(1).update_profile(calorie_target=value)


# ------------------------------------------------------------------ FR-11
def test_a_target_can_be_set_and_is_stored_on_the_account(logged_in):
    response = logged_in.post("/meals/target", data={"calorie_target": "2200", "date": TODAY})
    assert response.status_code == 302
    assert User.get(1).calorie_target == 2200
    page = logged_in.get("/meals").get_data(as_text=True)
    assert "Daily calorie target set to 2200 kcal." in page
    assert "2200" in page


def test_meals_page_prompts_when_no_target_is_set(logged_in):
    page = logged_in.get("/meals").get_data(as_text=True)
    assert "You have not set a daily calorie target yet." in page


def test_intake_is_compared_with_the_target(logged_in):
    set_target(2200)
    add_meal(800)
    add_meal(400)
    page = logged_in.get("/meals").get_data(as_text=True)
    assert "1200" in page and "1000" in page          # intake and remaining
    assert "1000 kcal left of your 2200 kcal target." in page


def test_exceeding_the_target_is_shown_without_blocking_meal_entry(logged_in):
    set_target(2000)
    add_meal(2500)
    page = logged_in.get("/meals").get_data(as_text=True)
    assert "You are 500 kcal over your 2000 kcal target." in page
    assert "Over target" in page
    assert logged_in.post("/meals/new", data={
        "date": TODAY, "meal_type": "lunch", "item_name": ["Soup"], "quantity": ["1"],
        "serving": ["bowl"], "calories": ["200"]}).status_code == 302
    assert Meal.daily_total(1, TODAY)[0] == 2700


def test_the_target_is_recalculated_when_meals_change(logged_in):
    set_target(2000)
    add_meal(500)
    assert "1500 kcal left of your 2000 kcal target." in logged_in.get("/meals").get_data(as_text=True)
    add_meal(1000)
    assert "500 kcal left of your 2000 kcal target." in logged_in.get("/meals").get_data(as_text=True)


def test_invalid_targets_are_rejected_and_the_old_target_is_kept(logged_in):
    set_target(2200)
    for value, message in (("", "Daily calorie target is required."),
                           ("0", "Daily calorie target must be at least 500."),
                           ("-100", "Daily calorie target must be at least 500."),
                           ("lots", "Daily calorie target must be a number."),
                           ("99999", "Daily calorie target must be at most 10000."),
                           ("2100.5", "Daily calorie target must be a whole number.")):
        page = logged_in.post("/meals/target", data={"calorie_target": value},
                              follow_redirects=True).get_data(as_text=True)
        assert message in page
        assert User.get(1).calorie_target == 2200


def test_setting_a_target_requires_login(client):
    response = client.post("/meals/target", data={"calorie_target": "2000"})
    assert response.status_code == 302 and "/login" in response.headers["Location"]


def test_target_is_per_user(client, auth):
    auth.register_and_login()
    client.post("/meals/target", data={"calorie_target": "1800"})
    client.post("/logout")
    auth.register_and_login(name="Other", email="other@example.com")
    assert User.find_by_email("other@example.com").calorie_target is None
    assert "You have not set a daily calorie target yet." in client.get("/meals").get_data(as_text=True)
    assert User.find_by_email("test@example.com").calorie_target == 1800
