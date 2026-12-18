"""Integration: every goals route, driven through the test client."""
from datetime import date, timedelta

from models.goal import Goal
from models.workout import Workout

TODAY = date.today()
FORM = {"goal_type": "workout_count", "target_value": "4",
        "start_date": (TODAY - timedelta(days=7)).isoformat(), "target_date": TODAY.isoformat()}


def make_goal(user_id=1, goal_type="workout_count", target=4):
    return Goal.create(user_id, goal_type, target, (TODAY - timedelta(days=7)).isoformat(),
                       TODAY.isoformat())


# --------------------------------------------------------------- route tests
def test_route_goal_index(member, flow):
    flow.get("/goals", expect="Fitness goals")


def test_route_goal_create(member, flow):
    flow.get("/goals/new", expect="Create a goal")
    flow.post("/goals/new", FORM, expect="Goal created.")
    assert len(Goal.for_user(1)) == 1


def test_route_goal_edit(member, flow):
    goal = make_goal()
    flow.get(f"/goals/{goal.goal_id}/edit", expect="Edit goal")
    flow.post(f"/goals/{goal.goal_id}/edit", dict(FORM, target_value="5"), expect="Goal updated.")
    assert Goal.get(goal.goal_id).target_value == 5


def test_route_goal_change_status(member, flow):
    goal = make_goal()
    flow.post(f"/goals/{goal.goal_id}/status", {"status": "completed"},
              expect="Goal marked as completed.")
    assert Goal.get(goal.goal_id).status == "completed"


# ---------------------------------------------------------------- main flow
def test_a_goal_shows_its_progress_from_the_recorded_workouts(member, flow):
    Workout.create(1, "Running", TODAY.isoformat(), 30, "medium")
    make_goal(target=1)
    page = flow.get("/goals")
    assert "of 1 workouts/week" in page          # the target the goal was created with
    assert "1 record(s) between" in page         # the workout the progress was measured from


def test_a_closed_goal_can_be_reactivated(member, flow):
    goal = make_goal()
    goal.set_status("discontinued")
    flow.post(f"/goals/{goal.goal_id}/status", {"status": "active"}, expect="Goal reactivated.")
    assert Goal.get(goal.goal_id).status == "active"


# ---------------------------------------------------------- alternate flows
def test_an_invalid_goal_form_is_refused(member, flow):
    flow.post("/goals/new", {"goal_type": "run_faster", "target_value": ""},
              status=400, expect="That goal type is not supported.")
    assert Goal.for_user(1) == []


def test_a_target_outside_the_range_for_its_type_is_refused(member, flow):
    flow.post("/goals/new", dict(FORM, target_value="99"), status=400,
              expect="Target value must be at most 21.")


def test_a_target_date_before_the_start_date_is_refused(member, flow):
    flow.post("/goals/new", dict(FORM, start_date="2026-12-10", target_date="2026-12-01"),
              status=400, expect="Target date must be after the start date.")


def test_another_users_goal_cannot_be_changed(member, flow, neighbour):
    theirs = make_goal(user_id=neighbour.user_id)
    flow.post(f"/goals/{theirs.goal_id}/edit", dict(FORM), expect="That goal was not found.")
    flow.post(f"/goals/{theirs.goal_id}/status", {"status": "completed"}, expect="That goal was not found.")
    assert Goal.get(theirs.goal_id).status == "active"


def test_an_invalid_status_is_refused(member, flow):
    goal = make_goal()
    flow.post(f"/goals/{goal.goal_id}/status", {"status": "paused"}, expect="Choose a valid goal status.")


def test_a_closed_goal_cannot_be_closed_again(member, flow):
    goal = make_goal()
    goal.set_status("completed")
    page = flow.post_and_follow(f"/goals/{goal.goal_id}/status", {"status": "discontinued"})
    assert "A completed goal cannot be marked as discontinued." in page
    assert Goal.get(goal.goal_id).status == "completed"


def test_a_read_failure_shows_the_goals_empty_state(member, flow, broken):
    broken(Goal, "for_user")
    flow.get("/goals", expect="Your goals are temporarily unavailable.")


def test_a_create_failure_is_reported(member, flow, broken):
    broken(Goal, "create")
    flow.post("/goals/new", FORM, status=500, expect="The goal could not be saved.")


def test_an_update_failure_keeps_the_previous_goal(member, flow, broken):
    goal = make_goal()
    broken(Goal, "save")
    flow.post(f"/goals/{goal.goal_id}/edit", dict(FORM, target_value="9"), status=500,
              expect="Your previous values were kept.")
    assert Goal.get(goal.goal_id).target_value == 4


def test_a_progress_failure_does_not_hide_the_goal(member, flow, broken):
    make_goal()
    broken(Workout, "for_user")
    flow.get("/goals", expect="Progress cannot be calculated for this goal.")
