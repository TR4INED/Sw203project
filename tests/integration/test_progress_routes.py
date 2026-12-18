"""Integration: the progress route, driven through the test client."""
from models.workout import Workout


# --------------------------------------------------------------- route test
def test_route_progress_index(member, flow):
    flow.get("/progress", expect="Progress")


# ---------------------------------------------------------------- main flow
def test_the_charts_are_drawn_from_the_recorded_workouts(busy_member, flow):
    page = flow.get("/progress?period=weekly&count=4")
    assert "Workouts recorded" in page
    assert "Workout duration (minutes)" in page
    assert "Calories eaten (kcal)" in page
    assert "No data recorded in this period." not in page


def test_the_daily_view_shows_one_bar_per_day(busy_member, flow):
    page = flow.get("/progress?period=daily&count=7")
    assert "Each bar is one day, ending today." in page


def test_an_empty_account_is_told_what_to_do(member, flow):
    flow.get("/progress", expect="There is not enough recorded data in this period")


# ---------------------------------------------------------- alternate flows
def test_an_invalid_period_falls_back_to_weekly(member, flow):
    page = flow.get("/progress?period=hourly")
    assert "Choose a valid period: weekly or daily." in page
    assert "Each bar is one week, ending today." in page


def test_an_invalid_range_falls_back_to_the_default(member, flow):
    page = flow.get("/progress?period=weekly&count=3")
    assert "Choose a valid range: 4, 8, 12." in page


def test_a_read_failure_is_reported(member, flow, broken):
    broken(Workout, "for_user")
    flow.get("/progress", expect="Your progress data could not be retrieved")
