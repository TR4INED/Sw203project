from datetime import date, timedelta

from models.food_item import FoodItem
from models.meal import Meal
from models.user import User
from models.workout import Workout

TODAY = date.today().isoformat()


def set_target(value):
    User.get(1).update_profile(calorie_target=value)


def add_workout(day=TODAY, minutes=30, calories=200.0):
    return Workout.create(1, "Running", day, minutes, "medium", calories=calories)


def add_meal(day=TODAY, calories=500):
    meal = Meal.create(1, day, "breakfast")
    FoodItem.create(meal.meal_id, "Oats", 1, "bowl", str(calories))
    return meal


def test_summary_combines_workouts_nutrition_and_target(logged_in):
    add_workout(minutes=30, calories=200.0)
    add_workout(minutes=45, calories=300.0)
    add_meal(calories=1200)
    set_target(2000)
    page = logged_in.get("/summary").get_data(as_text=True)
    assert "2 workout(s)" in page and "75 minutes" in page
    assert "500 kcal" in page            # estimated calories burned
    assert "1200 kcal eaten" in page
    assert "800 kcal remaining" in page and "Target 2000 kcal" in page


def test_summary_reports_an_exceeded_target(logged_in):
    add_meal(calories=2500)
    set_target(2000)
    page = logged_in.get("/summary").get_data(as_text=True)
    assert "Target exceeded by 500 kcal" in page


def test_summary_prompts_for_a_target_when_none_is_set(logged_in):
    add_meal(calories=800)
    page = logged_in.get("/summary").get_data(as_text=True)
    assert "You have not set a daily calorie target." in page


def test_summary_empty_day_states(logged_in):
    page = logged_in.get("/summary").get_data(as_text=True)
    assert f"No workouts recorded on {TODAY}." in page
    assert f"No meals recorded on {TODAY}." in page
    assert "You have no active goals." in page


def test_summary_shows_only_active_goals(logged_in):
    week_ahead = (date.today() + timedelta(days=7)).isoformat()
    logged_in.post("/goals/new", data={"goal_type": "workout_count", "target_value": "4",
                                       "start_date": TODAY, "target_date": week_ahead})
    logged_in.post("/goals/new", data={"goal_type": "workout_minutes", "target_value": "120",
                                       "start_date": TODAY, "target_date": week_ahead})
    logged_in.post("/goals/2/status", data={"status": "completed"})
    page = logged_in.get("/summary").get_data(as_text=True)
    assert "Workouts per week" in page
    assert "Workout minutes per week" not in page


def test_summary_reads_a_past_date(logged_in):
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    add_workout(day=yesterday, minutes=20, calories=120.0)
    page = logged_in.get(f"/summary?date={yesterday}").get_data(as_text=True)
    assert "1 workout(s)" in page and "20 minutes" in page


def test_summary_rejects_an_invalid_date(logged_in):
    response = logged_in.get("/summary?date=31-12-2025", follow_redirects=True)
    page = response.get_data(as_text=True)
    assert "Summary date is not valid." in page
    assert f"No workouts recorded on {TODAY}." in page


def test_one_missing_category_does_not_hide_the_others(logged_in, monkeypatch):
    add_meal(calories=700)

    def broken(user_id):
        raise OSError("cannot read the file")

    monkeypatch.setattr(Workout, "for_user", staticmethod(broken))
    page = logged_in.get("/summary").get_data(as_text=True)
    assert "Your workout records are temporarily unavailable" in page
    assert "700 kcal eaten" in page


def test_summary_requires_login(client):
    response = client.get("/summary")
    assert response.status_code == 302 and "/login" in response.headers["Location"]
