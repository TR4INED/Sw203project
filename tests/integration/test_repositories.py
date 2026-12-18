"""Integration: the repository layer against a temporary store.

Every mapping is checked in both directions (row -> entity -> row), and the ordering
rules each query owns are checked where they are produced.
"""
from datetime import date

import pytest

from models.food_item import FoodItem
from models.goal import Goal
from models.meal import Meal
from models.measurement import Measurement
from models.routine import Routine
from models.routine_exercise import RoutineExercise
from models.user import User
from models.workout import Workout
from repositories import build_registry
from repositories.base import to_float, to_int

TODAY = date.today().isoformat()


@pytest.fixture()
def repositories(tmp_path):
    return build_registry(str(tmp_path))


# ------------------------------------------------------------- the number helpers
def test_to_float_handles_missing_and_invalid_values():
    assert to_float("72.5") == 72.5
    assert to_float(3) == 3.0
    assert to_float(None) is None
    assert to_float("") is None
    assert to_float("not a number") is None


def test_to_int_handles_missing_and_invalid_values():
    assert to_int("72") == 72
    assert to_int("72.9") == 72
    assert to_int(None) is None
    assert to_int("") is None
    assert to_int("not a number") is None


# --------------------------------------------------------------- the CSV store
def test_a_missing_file_is_created_with_its_header(repositories, tmp_path):
    repositories.users.get(1)
    assert (tmp_path / "users.csv").exists()
    assert (tmp_path / "users.csv").read_text().startswith("userId,name,email")


def test_an_update_or_delete_of_a_missing_row_reports_nothing_done(repositories):
    assert repositories.workouts.save(Workout(99, 1, "Running", TODAY, 30, "medium")) is False
    assert repositories.workouts.delete(99) is False


# ------------------------------------------------------------- user round trip
def test_a_user_round_trips_through_the_file(repositories):
    created = repositories.users.add("Test User", "test@example.com", "hash", units="imperial")
    again = repositories.users.get(created.user_id)
    assert (again.name, again.email, again.units) == ("Test User", "test@example.com", "imperial")
    assert repositories.users.find_by_email("TEST@example.com").user_id == created.user_id
    assert repositories.users.email_exists("nobody@example.com") is False


def test_a_profile_update_returns_only_the_fields_it_applied(repositories):
    user = repositories.users.add("Test User", "test@example.com", "hash")
    applied = repositories.users.update(user.user_id, weight_kg=70.5, not_a_column="ignored")
    assert applied == {"weight_kg": 70.5}
    assert repositories.users.get(user.user_id).weight_kg == 70.5


# ----------------------------------------------------------- workout round trip
def test_a_workout_round_trips_and_is_ordered_newest_first(repositories):
    repositories.workouts.add(1, "Walking", "2026-12-01", 20, "low")
    repositories.workouts.add(1, "Running", "2026-12-05", 30, "high", 12, "Fast", 400.5)
    workouts = repositories.workouts.for_user(1)
    assert [workout.activity for workout in workouts] == ["Running", "Walking"]
    assert (workouts[0].reps, workouts[0].notes, workouts[0].calories) == (12, "Fast", 400.5)
    assert repositories.workouts.get_for_user(workouts[0].workout_id, 2) is None


# -------------------------------------------------------------- meal round trip
def test_a_meal_and_its_items_round_trip(repositories):
    meal = repositories.meals.add(1, TODAY, "lunch")
    repositories.food_items.add(meal.meal_id, "Rice", "1.5", "cup", "320")
    repositories.food_items.add(meal.meal_id, "Chicken", "2", "pieces", "250")
    items = repositories.food_items.for_meal(meal.meal_id)
    assert [item.name for item in items] == ["Rice", "Chicken"]
    assert repositories.food_items.delete_for_meal(meal.meal_id) == 2
    assert repositories.food_items.for_meal(meal.meal_id) == []


def test_meals_for_a_day_are_in_the_order_they_were_recorded(repositories):
    first = repositories.meals.add(1, TODAY, "breakfast")
    second = repositories.meals.add(1, TODAY, "lunch")
    assert [meal.meal_id for meal in repositories.meals.for_user_on(1, TODAY)] == \
        [first.meal_id, second.meal_id]


# -------------------------------------------------------------- goal round trip
def test_goals_come_back_active_first(repositories):
    repositories.goals.add(1, "workout_count", 4, "2026-12-01", "2026-12-28", status="completed")
    repositories.goals.add(1, "workout_minutes", 180, "2026-11-01", "2026-11-28", status="active")
    goals = repositories.goals.for_user(1)
    assert [goal.status for goal in goals] == ["active", "completed"]
    assert [goal.goal_id for goal in repositories.goals.active_for_user(1)] == [goals[0].goal_id]
    assert goals[0].target_value == 180.0


# ------------------------------------------------------------ routine round trip
def test_routines_come_back_newest_first_and_exercises_in_order(repositories):
    old = repositories.routines.add(1, "Old routine", "", created_date="2026-12-01")
    new = repositories.routines.add(1, "New routine", "", created_date="2026-12-05")
    assert [routine.title for routine in repositories.routines.for_user(1)] == \
        ["New routine", "Old routine"]
    repositories.routine_exercises.replace_for_routine(old.routine_id, [
        {"name": "Bench press", "sets": 4, "reps": 8},
        {"name": "Plank", "sets": 3, "minutes": 1}])
    exercises = repositories.routine_exercises.for_routine(old.routine_id)
    assert [(e.name, e.position) for e in exercises] == [("Bench press", 1), ("Plank", 2)]
    assert exercises[1].minutes == 1 and exercises[1].reps is None


def test_published_routines_come_back_newest_publication_first(repositories):
    repositories.routines.add(2, "First", "", published_on="2026-12-01", is_published=True)
    repositories.routines.add(2, "Second", "", published_on="2026-12-05", is_published=True)
    repositories.routines.add(2, "Draft", "")
    assert [routine.title for routine in repositories.routines.published()] == ["Second", "First"]
    assert repositories.routines.published(exclude_user_id=2) == []


def test_replacing_the_exercise_list_removes_the_old_one(repositories):
    routine = repositories.routines.add(1, "Push day", "")
    repositories.routine_exercises.replace_for_routine(routine.routine_id,
                                                       [{"name": "Bench press", "sets": 4, "reps": 8}])
    repositories.routine_exercises.replace_for_routine(routine.routine_id,
                                                       [{"name": "Overhead press", "sets": 3, "reps": 10}])
    assert [e.name for e in repositories.routine_exercises.for_routine(routine.routine_id)] == \
        ["Overhead press"]


# -------------------------------------------------------- measurement round trip
def test_a_measurement_round_trips_with_its_optional_values(repositories):
    entry = repositories.measurements.add(1, TODAY, 72.5, 80.0)
    again = repositories.measurements.get(entry.measurement_id)
    assert (again.weight_kg, again.waist_cm, again.chest_cm, again.hips_cm) == (72.5, 80.0, None, None)
    assert again.has_circumferences() is True


def test_measurements_come_back_newest_first_and_latest_is_the_first(repositories):
    repositories.measurements.add(1, "2026-12-01", 73.0)
    repositories.measurements.add(1, "2026-12-08", 72.0)
    assert [entry.date for entry in repositories.measurements.for_user(1)] == \
        ["2026-12-08", "2026-12-01"]
    assert repositories.measurements.latest_for_user(1).date == "2026-12-08"
    assert repositories.measurements.latest_for_user(2) is None


def test_a_measurement_of_another_user_is_not_returned(repositories):
    entry = repositories.measurements.add(2, TODAY, 60.0)
    assert repositories.measurements.get_for_user(entry.measurement_id, 1) is None
    assert repositories.measurements.for_user(1) == []
    assert repositories.measurements.for_user_on(1, TODAY) == []


def test_a_measurement_can_be_changed_and_deleted(repositories):
    entry = repositories.measurements.add(1, TODAY, 72.5, 80.0)
    entry.weight_kg, entry.waist_cm = 71.5, None
    assert repositories.measurements.save(entry) is True
    saved = repositories.measurements.get(entry.measurement_id)
    assert (saved.weight_kg, saved.waist_cm) == (71.5, None)
    assert repositories.measurements.delete(entry.measurement_id) is True
    assert repositories.measurements.get(entry.measurement_id) is None


# ------------------------------------------------------------- the registry
def test_the_registry_holds_every_repository_and_one_shared_store(repositories):
    names = {"users", "workouts", "meals", "food_items", "goals", "routines",
             "routine_exercises", "measurements"}
    for name in names:
        assert getattr(repositories, name) is not None
        assert getattr(repositories, name)._store is repositories.store
