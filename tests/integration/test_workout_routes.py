"""Integration: every workouts route, driven through the test client."""
from datetime import date

from models.workout import Workout

TODAY = date.today().isoformat()
FORM = {"activity": "Running", "date": TODAY, "minutes": "30", "intensity": "medium",
        "reps": "", "notes": "Morning jog"}


# --------------------------------------------------------------- route tests
def test_route_tracker_history(member, flow):
    flow.get("/workouts", expect="Workout history")


def test_route_tracker_add_workout(member, flow):
    flow.get("/workouts/new", expect="Record a workout")
    flow.post("/workouts/new", FORM, expect="Workout saved.")
    assert len(Workout.for_user(1)) == 1


def test_route_tracker_edit_workout(member, flow):
    Workout.create(1, "Running", TODAY, 30, "medium")
    flow.get("/workouts/1/edit", expect="Edit workout")
    flow.post("/workouts/1/edit", dict(FORM, minutes="45"), expect="Workout updated.")
    assert Workout.for_user(1)[0].minutes == 45


def test_route_tracker_delete_workout(member, flow):
    Workout.create(1, "Running", TODAY, 30, "medium")
    flow.get("/workouts/1/delete", expect="Delete this workout?")
    flow.post("/workouts/1/delete", expect="Workout deleted.")
    assert Workout.for_user(1) == []


# ---------------------------------------------------------------- main flow
def test_a_workout_is_saved_with_its_calorie_estimate(member, flow):
    flow.post("/workouts/new", FORM, expect="Workout saved.")
    workout = Workout.for_user(1)[0]
    assert (workout.activity, workout.minutes, workout.intensity) == ("Running", 30, "medium")
    assert workout.calories == 343.0          # MET 9.8 x 70 kg x 0.5 h
    flow.get("/workouts", expect="about 343 kcal")


def test_a_workout_without_a_weight_gets_no_estimate(auth, flow):
    auth.register_and_login()                 # no weight in the profile yet
    flow.post("/workouts/new", FORM, expect="Add your weight in your profile")
    assert Workout.for_user(1)[0].calories is None


def test_the_history_lists_every_workout_newest_first(member, flow):
    Workout.create(1, "Walking", "2026-12-01", 20, "low")
    Workout.create(1, "Running", "2026-12-05", 30, "high")
    page = flow.get("/workouts")
    assert page.index("Running") < page.index("Walking")


# ---------------------------------------------------------- alternate flows
def test_an_invalid_workout_form_is_refused(member, flow):
    flow.post("/workouts/new", {"activity": "", "date": "", "minutes": "0", "intensity": "extreme"},
              status=400, expect="Activity name is required.")
    assert Workout.for_user(1) == []


def test_another_users_workout_cannot_be_edited_or_deleted(member, flow, neighbour):
    theirs = Workout.create(neighbour.user_id, "Swimming", TODAY, 20, "low")
    flow.post(f"/workouts/{theirs.workout_id}/edit", dict(FORM), expect="That workout was not found.")
    flow.post(f"/workouts/{theirs.workout_id}/delete", expect="That workout was not found.")
    assert Workout.get_for_user(theirs.workout_id, neighbour.user_id) is not None


def test_a_workout_that_does_not_exist_is_reported(member, flow):
    flow.post("/workouts/999/edit", dict(FORM), expect="That workout was not found.")


def test_a_read_failure_shows_the_history_empty_state(member, flow, broken):
    broken(Workout, "for_user")
    flow.get("/workouts", expect="Your workout history is temporarily unavailable.")


def test_a_write_failure_is_reported(member, flow, broken):
    broken(Workout, "create")
    flow.post("/workouts/new", FORM, status=500, expect="The workout could not be saved.")


def test_an_update_failure_keeps_the_previous_workout(member, flow, broken):
    Workout.create(1, "Running", TODAY, 30, "medium")
    broken(Workout, "save")
    flow.post("/workouts/1/edit", dict(FORM, minutes="99"), status=500,
              expect="Your previous data was kept.")
    assert Workout.for_user(1)[0].minutes == 30


def test_a_delete_failure_is_reported(member, flow, broken):
    Workout.create(1, "Running", TODAY, 30, "medium")
    broken(Workout, "delete")
    flow.post("/workouts/1/delete", expect="The workout could not be deleted.")
    assert len(Workout.for_user(1)) == 1
