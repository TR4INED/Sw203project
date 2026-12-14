from datetime import date, timedelta

from models.food_item import FoodItem
from models.goal import Goal
from models.meal import Meal
from models.workout import Workout

TODAY = date.today()
TODAY_TEXT = TODAY.isoformat()
WEEK_AGO = (TODAY - timedelta(days=6)).isoformat()


def goal_data(**overrides):
    data = {"goal_type": "workout_count", "target_value": "4",
            "start_date": WEEK_AGO, "target_date": TODAY_TEXT}
    data.update(overrides)
    return data


def add_workout(day=TODAY_TEXT, minutes=30, calories=200.0, activity="Running"):
    return Workout.create(1, activity, day, minutes, "medium", calories=calories)


def add_meal(day=TODAY_TEXT, calories=500):
    meal = Meal.create(1, day, "breakfast")
    FoodItem.create(meal.meal_id, "Oats", 1, "bowl", str(calories))
    return meal


# ------------------------------------------------------------------ FR-12
def test_create_goal_saves_it_for_the_user(logged_in):
    response = logged_in.post("/goals/new", data=goal_data())
    assert response.status_code == 302
    goals = Goal.for_user(1)
    assert len(goals) == 1
    assert goals[0].goal_type == "workout_count" and goals[0].target_value == 4
    assert goals[0].status == "active" and goals[0].user_id == 1


def test_goal_page_shows_progress_from_recorded_workouts(logged_in):
    for _ in range(3):
        add_workout()
    logged_in.post("/goals/new", data=goal_data())
    page = logged_in.get("/goals").get_data(as_text=True)
    assert "Workouts per week" in page and "4 workouts/week" in page
    assert "3.0" in page and "Active" in page


def test_missing_and_invalid_target_values_are_rejected(logged_in):
    page = logged_in.post("/goals/new", data=goal_data(target_value="")).get_data(as_text=True)
    assert "Target value is required." in page
    page = logged_in.post("/goals/new", data=goal_data(target_value="0")).get_data(as_text=True)
    assert "Target value must be at least 1." in page
    page = logged_in.post("/goals/new", data=goal_data(target_value="lots")).get_data(as_text=True)
    assert "Target value must be a number." in page
    assert Goal.for_user(1) == []


def test_unsupported_goal_type_lists_the_available_types(logged_in):
    response = logged_in.post("/goals/new", data=goal_data(goal_type="run_a_marathon"))
    page = response.get_data(as_text=True)
    assert response.status_code == 400
    assert "That goal type is not supported." in page and "Workouts per week" in page
    assert Goal.for_user(1) == []


def test_target_date_must_be_after_the_start_date(logged_in):
    page = logged_in.post("/goals/new", data=goal_data(start_date=TODAY_TEXT, target_date=WEEK_AGO)) \
        .get_data(as_text=True)
    assert "Target date must be after the start date." in page
    assert Goal.for_user(1) == []


def test_blank_dates_start_today_and_run_for_four_weeks(logged_in):
    logged_in.post("/goals/new", data=goal_data(start_date="", target_date=""))
    goal = Goal.for_user(1)[0]
    assert goal.start_date == TODAY_TEXT
    assert goal.target_date == (TODAY + timedelta(days=28)).isoformat()


# ------------------------------------------------------------------ FR-13
def test_edit_goal_changes_the_target_value(logged_in):
    logged_in.post("/goals/new", data=goal_data())
    assert 'value="4"' in logged_in.get("/goals/1/edit").get_data(as_text=True)
    response = logged_in.post("/goals/1/edit", data=goal_data(target_value="6"))
    assert response.status_code == 302
    assert Goal.for_user(1)[0].target_value == 6


def test_invalid_edit_keeps_the_saved_goal(logged_in):
    logged_in.post("/goals/new", data=goal_data())
    response = logged_in.post("/goals/1/edit", data=goal_data(target_value="0"))
    assert response.status_code == 400
    assert "Target value must be at least 1." in response.get_data(as_text=True)
    assert Goal.for_user(1)[0].target_value == 4


def test_goal_can_be_marked_completed_and_reactivated(logged_in):
    logged_in.post("/goals/new", data=goal_data())
    logged_in.post("/goals/1/status", data={"status": "completed"})
    assert Goal.for_user(1)[0].status == "completed"
    logged_in.post("/goals/1/status", data={"status": "active"})
    assert Goal.for_user(1)[0].status == "active"


def test_discontinuing_a_goal_keeps_the_workout_and_meal_history(logged_in):
    add_workout()
    add_meal()
    logged_in.post("/goals/new", data=goal_data())
    page = logged_in.post("/goals/1/status", data={"status": "discontinued"}, follow_redirects=True) \
        .get_data(as_text=True)
    assert "Goal discontinued." in page
    assert Goal.for_user(1)[0].status == "discontinued"
    assert len(Workout.for_user(1)) == 1 and Meal.daily_total(1, TODAY_TEXT)[0] == 500


def test_a_closed_goal_cannot_be_edited_until_it_is_reactivated(logged_in):
    logged_in.post("/goals/new", data=goal_data())
    logged_in.post("/goals/1/status", data={"status": "completed"})
    page = logged_in.post("/goals/1/edit", data=goal_data(target_value="9"), follow_redirects=True) \
        .get_data(as_text=True)
    assert "This goal is completed, so it cannot be changed." in page
    assert Goal.for_user(1)[0].target_value == 4


def test_inconsistent_status_changes_are_refused(logged_in):
    logged_in.post("/goals/new", data=goal_data())
    logged_in.post("/goals/1/status", data={"status": "completed"})
    page = logged_in.post("/goals/1/status", data={"status": "completed"}, follow_redirects=True) \
        .get_data(as_text=True)
    assert "A completed goal cannot be marked as completed." in page
    assert Goal.for_user(1)[0].status == "completed"


def test_unknown_status_value_is_refused(logged_in):
    logged_in.post("/goals/new", data=goal_data())
    page = logged_in.post("/goals/1/status", data={"status": "paused"}, follow_redirects=True) \
        .get_data(as_text=True)
    assert "Choose a valid goal status." in page
    assert Goal.for_user(1)[0].status == "active"


def test_goals_of_other_users_are_private(client, auth):
    auth.register_and_login()
    client.post("/goals/new", data=goal_data())
    client.post("/logout")
    auth.register_and_login(name="Other", email="other@example.com")
    page = client.post("/goals/1/edit", data=goal_data(target_value="9"), follow_redirects=True) \
        .get_data(as_text=True)
    assert "That goal was not found." in page
    page = client.post("/goals/1/status", data={"status": "discontinued"}, follow_redirects=True) \
        .get_data(as_text=True)
    assert "That goal was not found." in page
    assert Goal.for_user(1)[0].status == "active" and Goal.for_user(1)[0].target_value == 4
    assert "You have not created any goals yet." in client.get("/goals").get_data(as_text=True)


def test_goal_pages_require_login(client):
    for path in ("/goals", "/goals/new", "/goals/1/edit"):
        response = client.get(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]


# --------------------------------------------------------------- progress
def test_workout_minutes_goal_sums_the_minutes_of_the_period(logged_in):
    add_workout(minutes=30)
    add_workout(minutes=45)
    logged_in.post("/goals/new", data=goal_data(goal_type="workout_minutes", target_value="120"))
    progress = Goal.for_user(1)[0].progress()
    assert progress["current"] == 75.0 and progress["percent"] == 62.5 and progress["records"] == 2


def test_calorie_intake_goal_uses_the_average_daily_intake(logged_in):
    add_meal(calories=1000)
    add_meal(day=(TODAY - timedelta(days=1)).isoformat(), calories=500)
    logged_in.post("/goals/new", data=goal_data(goal_type="calorie_intake", target_value="2000"))
    progress = Goal.for_user(1)[0].progress()
    assert progress["days"] == 7
    assert progress["current"] == 750.0  # 1500 kcal over the two days that have meals
    assert progress["records"] == 2 and progress["met"] is True


def test_a_goal_with_no_records_is_not_reported_as_met(logged_in):
    logged_in.post("/goals/new", data=goal_data(goal_type="calorie_intake", target_value="2000"))
    progress = Goal.for_user(1)[0].progress()
    assert progress["current"] == 0 and progress["records"] == 0
    assert progress["met"] is False and progress["percent"] == 0.0


def test_goal_progress_stops_at_today(logged_in):
    logged_in.post("/goals/new", data=goal_data(start_date=WEEK_AGO,
                                                target_date=(TODAY + timedelta(days=14)).isoformat()))
    progress = Goal.for_user(1)[0].progress()
    assert progress["end"] == TODAY_TEXT and progress["days"] == 7


def test_goal_without_records_reports_zero(logged_in):
    logged_in.post("/goals/new", data=goal_data())
    progress = Goal.for_user(1)[0].progress()
    assert progress["current"] == 0.0 and progress["records"] == 0 and progress["met"] is False
    assert "No records in this period yet" in logged_in.get("/goals").get_data(as_text=True)


def test_damaged_goal_dates_do_not_break_the_page(logged_in):
    logged_in.post("/goals/new", data=goal_data())
    goal = Goal.for_user(1)[0]
    goal.start_date = "not-a-date"
    goal.save()
    assert goal.progress() is None
    page = logged_in.get("/goals").get_data(as_text=True)
    assert "Progress cannot be calculated for this goal." in page
