from datetime import date, timedelta

from models.food_item import FoodItem
from models.goal import Goal
from models.meal import Meal
from models.workout import Workout

TODAY = date.today()


def add_workout(day=TODAY, minutes=30, calories=200.0):
    return Workout.create(1, "Running", day.isoformat(), minutes, "medium", calories=calories)


def add_meal(day=TODAY, calories=500):
    meal = Meal.create(1, day.isoformat(), "breakfast")
    FoodItem.create(meal.meal_id, "Oats", 1, "bowl", str(calories))
    return meal


def count(text, needle):
    return text.count(needle)


def test_weekly_charts_show_the_recorded_workouts(logged_in):
    add_workout(minutes=30, calories=200.0)
    add_workout(minutes=45, calories=300.0)
    add_meal(calories=1200)
    page = logged_in.get("/progress").get_data(as_text=True)
    assert "Workouts recorded" in page and "Workout duration (minutes)" in page
    assert "Estimated calories burned (kcal)" in page and "Calories eaten (kcal)" in page
    assert "500" in page          # burned in this week
    assert "1200" in page         # eaten in this week
    assert "Target met so far." not in page


def test_workouts_are_also_grouped_by_activity(logged_in):
    Workout.create(1, "Running", TODAY.isoformat(), 30, "medium", calories=200.0)
    Workout.create(1, "Running", (TODAY - timedelta(days=1)).isoformat(), 20, "low", calories=100.0)
    Workout.create(1, "Yoga", TODAY.isoformat(), 15, "low", calories=40.0)
    page = logged_in.get("/progress").get_data(as_text=True)
    assert "Workouts by activity" in page
    running = page.index("Running")
    assert running < page.index("Yoga")
    assert "<td>2</td>" in page and "<td>50</td>" in page


def test_weekly_view_has_one_bucket_per_week(logged_in):
    add_workout()
    add_meal()
    page = logged_in.get("/progress?period=weekly&count=4").get_data(as_text=True)
    assert count(page, 'class="chart-col"') == 4 * 4  # four charts, four weeks each


def test_daily_view_has_one_bucket_per_day(logged_in):
    add_workout()
    add_meal()
    page = logged_in.get("/progress?period=daily&count=7").get_data(as_text=True)
    assert count(page, 'class="chart-col"') == 4 * 7
    assert "Each bar is one day" in page


def test_progress_says_when_there_is_not_enough_data(logged_in):
    page = logged_in.get("/progress").get_data(as_text=True)
    assert "There is not enough recorded data in this period for a complete trend." in page
    assert "No data recorded in this period." in page


def test_invalid_period_and_range_are_refused(logged_in):
    page = logged_in.get("/progress?period=monthly", follow_redirects=True).get_data(as_text=True)
    assert "Choose a valid period: weekly or daily." in page
    page = logged_in.get("/progress?count=99", follow_redirects=True).get_data(as_text=True)
    assert "Choose a valid range: 4, 8, 12." in page
    page = logged_in.get("/progress?period=daily&count=abc", follow_redirects=True).get_data(as_text=True)
    assert "Choose a valid range: 7, 14, 30." in page


def test_goal_progress_is_charted(logged_in):
    for _ in range(2):
        add_workout()
    Goal.create(1, "workout_count", 4, (TODAY - timedelta(days=6)).isoformat(), TODAY.isoformat())
    page = logged_in.get("/progress").get_data(as_text=True)
    assert "Progress toward your goals" in page and "Workouts per week" in page
    assert "2.0 of 4 workouts/week" in page


def test_progress_page_without_goals_explains_it(logged_in):
    page = logged_in.get("/progress").get_data(as_text=True)
    assert "You have no active goals, so there is no goal progress to show." in page


def test_progress_reports_a_retrieval_failure(logged_in, monkeypatch):
    def broken(user_id):
        raise OSError("cannot read the file")

    monkeypatch.setattr(Workout, "for_user", staticmethod(broken))
    page = logged_in.get("/progress", follow_redirects=True).get_data(as_text=True)
    assert "Your progress data could not be retrieved" in page
    assert "The charts cannot be drawn right now" in page


def test_progress_requires_login(client):
    response = client.get("/progress")
    assert response.status_code == 302 and "/login" in response.headers["Location"]
