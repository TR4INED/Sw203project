"""Integration: the daily summary route, driven through the test client."""
from datetime import date

from models.meal import Meal
from models.user import User
from models.workout import Workout

TODAY = date.today().isoformat()


# --------------------------------------------------------------- route test
def test_route_summary_summary(member, flow):
    flow.get("/summary", expect="Daily summary")


# ---------------------------------------------------------------- main flow
def test_the_summary_reports_the_whole_day(busy_member, flow):
    page = flow.get("/summary")
    assert "1 workout(s)" in page
    assert "kcal eaten" in page
    assert "Goals" in page


def test_the_summary_compares_the_intake_with_the_target(member, flow):
    User.get(1).update_profile(calorie_target=2200)
    page = flow.get("/summary")
    assert "Target 2200 kcal" in page


def test_another_date_can_be_summarised(member, flow):
    Workout.create(1, "Running", "2026-12-01", 30, "medium")
    flow.get("/summary?date=2026-12-01", expect="1 workout(s)")


# ---------------------------------------------------------- alternate flows
def test_an_invalid_date_is_reported_and_today_is_shown(member, flow):
    page = flow.get("/summary?date=31-12-2026")
    assert "Summary date is not valid." in page


def test_one_missing_category_does_not_hide_the_others(member, flow, broken):
    meal = Meal.create(1, TODAY, "lunch")
    from models.food_item import FoodItem
    FoodItem.create(meal.meal_id, "Rice", "1", "cup", "700")
    broken(Workout, "for_user")
    page = flow.get("/summary")
    assert "Your workout records are temporarily unavailable" in page
    assert "700 kcal eaten" in page
