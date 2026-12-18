"""Integration: every routines route, driven through the test client."""
from models.routine import Routine
from models.routine_exercise import RoutineExercise

FORM = {"title": "Push day", "description": "Chest and shoulders",
        "exercise_name": ["Bench press", "Overhead press"], "sets": ["4", "3"],
        "reps": ["8", "10"], "minutes": ["", ""]}


def make_routine(user_id=1, title="Push day"):
    return Routine.create(user_id, title, "Chest and shoulders",
                          [{"name": "Bench press", "sets": 4, "reps": 8},
                           {"name": "Overhead press", "sets": 3, "reps": 10}])


# --------------------------------------------------------------- route tests
def test_route_routine_index(member, flow):
    flow.get("/routines", expect="Workout routines")


def test_route_routine_create(member, flow):
    flow.get("/routines/new", expect="Create a routine")
    flow.post("/routines/new", FORM, expect="Routine saved.")
    assert len(Routine.for_user(1)) == 1


def test_route_routine_detail(member, flow):
    routine = make_routine()
    flow.get(f"/routines/{routine.routine_id}", expect="Bench press")


def test_route_routine_edit(member, flow):
    routine = make_routine()
    flow.get(f"/routines/{routine.routine_id}/edit", expect="Edit routine")
    flow.post(f"/routines/{routine.routine_id}/edit", dict(FORM, title="Push day A"),
              expect="Routine updated.")
    assert Routine.get(routine.routine_id).title == "Push day A"


def test_route_routine_delete(member, flow):
    routine = make_routine()
    flow.get(f"/routines/{routine.routine_id}/delete", expect="Delete this routine?")
    flow.post(f"/routines/{routine.routine_id}/delete",
              expect="Routine deleted. Copies saved by other users are not affected.")
    assert Routine.get(routine.routine_id) is None


# ---------------------------------------------------------------- main flow
def test_a_routine_keeps_its_exercises_in_order(member, flow):
    flow.post("/routines/new", FORM, expect="Routine saved.")
    routine = Routine.for_user(1)[0]
    assert [exercise.name for exercise in routine.exercises()] == ["Bench press", "Overhead press"]
    assert [exercise.position for exercise in routine.exercises()] == [1, 2]


def test_editing_replaces_the_exercise_list(member, flow):
    routine = make_routine()
    flow.post(f"/routines/{routine.routine_id}/edit",
              {"title": "Push day", "description": "",
               "exercise_name": ["Dumbbell press"], "sets": ["3"], "reps": ["12"], "minutes": [""]},
              expect="Routine updated.")
    assert [exercise.name for exercise in routine.exercises()] == ["Dumbbell press"]


# ---------------------------------------------------------- alternate flows
def test_a_routine_without_a_title_is_refused(member, flow):
    flow.post("/routines/new", dict(FORM, title=""), status=400, expect="Routine title is required.")
    assert Routine.for_user(1) == []


def test_a_routine_without_exercises_is_refused(member, flow):
    flow.post("/routines/new", {"title": "Empty", "description": "", "exercise_name": [""],
                                "sets": [""], "reps": [""], "minutes": [""]},
              status=400, expect="Add at least one exercise with a name and repetitions or minutes.")


def test_an_exercise_without_reps_or_minutes_is_refused(member, flow):
    flow.post("/routines/new", {"title": "Push day", "description": "", "exercise_name": ["Plank"],
                                "sets": ["3"], "reps": [""], "minutes": [""]},
              status=400, expect="Exercise 1 needs repetitions or minutes.")


def test_another_users_routine_cannot_be_opened_or_changed(member, flow, neighbour):
    theirs = make_routine(user_id=neighbour.user_id, title="Sara's routine")
    flow.post(f"/routines/{theirs.routine_id}/edit", dict(FORM), expect="That routine was not found.")
    flow.post(f"/routines/{theirs.routine_id}/delete", expect="That routine was not found.")
    assert Routine.get(theirs.routine_id) is not None


def test_a_routine_that_does_not_exist_is_reported(member, flow):
    page = flow.post_and_follow("/routines/999/edit", dict(FORM))
    assert "That routine was not found." in page


def test_a_read_failure_shows_the_routines_empty_state(member, flow, broken):
    broken(Routine, "for_user")
    flow.get("/routines", expect="Your routines are temporarily unavailable.")


def test_a_create_failure_leaves_no_half_saved_routine(member, flow, broken, repositories):
    broken(repositories.routine_exercises, "replace_for_routine")
    flow.post("/routines/new", FORM, status=500, expect="The routine could not be saved.")
    assert Routine.for_user(1) == []


def test_a_delete_failure_is_reported(member, flow, broken):
    routine = make_routine()
    broken(Routine, "delete")
    flow.post(f"/routines/{routine.routine_id}/delete", expect="The routine could not be deleted.")
    assert Routine.get(routine.routine_id) is not None
