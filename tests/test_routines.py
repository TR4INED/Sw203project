from datetime import date, timedelta

from models.food_item import FoodItem
from models.meal import Meal
from models.routine import Routine
from models.routine_exercise import RoutineExercise
from models.workout import Workout

TODAY = date.today()
TODAY_TEXT = TODAY.isoformat()


def routine_data(**overrides):
    data = {"title": "Push day", "description": "Chest, shoulders and triceps",
            "exercise_name": ["Bench press", "Overhead press", "Plank"],
            "sets": ["4", "3", "3"], "reps": ["8", "10", ""], "minutes": ["", "", "1"]}
    data.update(overrides)
    return data


# ------------------------------------------------------------------ FR-16
def test_create_routine_saves_ordered_exercises(logged_in):
    response = logged_in.post("/routines/new", data=routine_data())
    assert response.status_code == 302 and "/routines/1" in response.headers["Location"]
    routine = Routine.for_user(1)[0]
    assert routine.title == "Push day" and routine.description == "Chest, shoulders and triceps"
    assert routine.is_published is False
    exercises = routine.exercises()
    assert [e.name for e in exercises] == ["Bench press", "Overhead press", "Plank"]
    assert [e.position for e in exercises] == [1, 2, 3]
    assert (exercises[0].sets, exercises[0].reps, exercises[0].minutes) == (4, 8, None)
    assert (exercises[2].sets, exercises[2].reps, exercises[2].minutes) == (3, None, 1)


def test_empty_exercise_rows_are_ignored(logged_in):
    data = routine_data(exercise_name=["Squat", "", ""], sets=["5", "", ""],
                        reps=["5", "", ""], minutes=["", "", ""])
    assert logged_in.post("/routines/new", data=data).status_code == 302
    assert [e.name for e in Routine.for_user(1)[0].exercises()] == ["Squat"]


def test_routine_title_is_required(logged_in):
    response = logged_in.post("/routines/new", data=routine_data(title=""))
    assert response.status_code == 400
    assert "Routine title is required." in response.get_data(as_text=True)
    assert Routine.for_user(1) == []


def test_routine_without_exercises_is_rejected(logged_in):
    response = logged_in.post("/routines/new", data=routine_data(
        exercise_name=["", "", ""], sets=["", "", ""], reps=["", "", ""], minutes=["", "", ""]))
    assert response.status_code == 400
    assert "Add at least one exercise with a name and repetitions or minutes." in response.get_data(as_text=True)
    assert Routine.for_user(1) == []


def test_invalid_exercise_details_are_identified(logged_in):
    response = logged_in.post("/routines/new", data=routine_data(
        exercise_name=["Bench press", "", "Plank", "Squat"],
        sets=["4", "3", "3", "99"], reps=["-8", "10", "", "5"], minutes=["", "", "", ""]))
    page = response.get_data(as_text=True)
    assert response.status_code == 400
    assert "Exercise 1 needs repetitions from 1 to 1000." in page
    assert "Exercise 2 needs a name." in page
    assert "Exercise 3 needs repetitions or minutes." in page
    assert "Exercise 4 needs sets from 1 to 50." in page
    assert Routine.for_user(1) == []


def test_routine_list_shows_the_routines(logged_in):
    assert "You have not created any routines yet." in logged_in.get("/routines").get_data(as_text=True)
    logged_in.post("/routines/new", data=routine_data())
    page = logged_in.get("/routines").get_data(as_text=True)
    assert "Push day" in page and "Bench press" not in page


def test_routine_detail_shows_the_exercises_in_order(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    page = logged_in.get("/routines/1").get_data(as_text=True)
    assert page.index("Bench press") < page.index("Overhead press") < page.index("Plank")
    assert "4 sets x 8 reps" in page and "3 sets x 1 minute" in page
    assert "Not published." in page


# ------------------------------------------------------------------ FR-17
def test_edit_routine_updates_the_exercise_list_and_order(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    assert 'value="Push day"' in logged_in.get("/routines/1/edit").get_data(as_text=True)
    response = logged_in.post("/routines/1/edit", data=routine_data(
        title="Push day v2", description="Updated",
        exercise_name=["Incline press", "Bench press"], sets=["3", "4"], reps=["12", "8"], minutes=["", ""]))
    assert response.status_code == 302
    routine = Routine.for_user(1)[0]
    assert routine.title == "Push day v2" and routine.description == "Updated"
    assert [e.name for e in routine.exercises()] == ["Incline press", "Bench press"]
    assert [e.position for e in routine.exercises()] == [1, 2]


def test_invalid_edit_keeps_the_saved_routine(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    response = logged_in.post("/routines/1/edit", data=routine_data(title="", reps=["0", "10", ""]))
    assert response.status_code == 400
    routine = Routine.for_user(1)[0]
    assert routine.title == "Push day"
    assert [e.name for e in routine.exercises()] == ["Bench press", "Overhead press", "Plank"]


def test_editing_a_published_routine_keeps_it_published(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    Routine.for_user(1)[0].set_published(True)
    logged_in.post("/routines/1/edit", data=routine_data(title="Push day v2"))
    routine = Routine.for_user(1)[0]
    assert routine.title == "Push day v2" and routine.is_published is True


def test_delete_asks_for_confirmation_and_removes_the_exercises(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    page = logged_in.get("/routines/1/delete").get_data(as_text=True)
    assert "Delete this routine?" in page and len(Routine.for_user(1)) == 1
    logged_in.post("/routines/1/delete")
    assert Routine.for_user(1) == [] and RoutineExercise.for_routine(1) == []


def test_deleting_a_routine_keeps_another_users_copy(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    original = Routine.for_user(1)[0]
    copy = original.copy_for(2)
    logged_in.post("/routines/1/delete")
    assert Routine.get(copy.routine_id) is not None
    assert [e.name for e in Routine.get(copy.routine_id).exercises()] == \
        ["Bench press", "Overhead press", "Plank"]


def test_editing_a_routine_does_not_change_a_saved_copy(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    original = Routine.for_user(1)[0]
    copy = original.copy_for(2)
    logged_in.post("/routines/1/edit", data=routine_data(title="Renamed", exercise_name=["Squat"],
                                                        sets=["5"], reps=["5"], minutes=[""]))
    saved = Routine.get(copy.routine_id)
    assert saved.title == "Push day"
    assert [e.name for e in saved.exercises()] == ["Bench press", "Overhead press", "Plank"]


def test_routines_of_other_users_are_private(client, auth):
    auth.register_and_login()
    client.post("/routines/new", data=routine_data())
    client.post("/logout")
    auth.register_and_login(name="Other", email="other@example.com")
    for path in ("/routines/1", "/routines/1/edit"):
        page = client.get(path, follow_redirects=True).get_data(as_text=True)
        assert "That routine was not found." in page
    page = client.post("/routines/1/edit", data=routine_data(title="Hijacked"), follow_redirects=True) \
        .get_data(as_text=True)
    assert "That routine was not found." in page
    page = client.post("/routines/1/delete", follow_redirects=True).get_data(as_text=True)
    assert "That routine was not found." in page
    assert Routine.get(1).title == "Push day"


def test_routine_pages_require_login(client):
    for path in ("/routines", "/routines/new", "/routines/1", "/routines/1/edit", "/routines/1/delete"):
        response = client.get(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]


# -------------------------------------------------- shared model behaviour
def test_routine_is_only_publishable_with_an_exercise(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    routine = Routine.for_user(1)[0]
    assert routine.is_publishable() is True
    routine.title = ""
    assert routine.is_publishable() is False


def test_routine_exercises_keep_their_order_after_editing(logged_in):
    logged_in.post("/routines/new", data=routine_data())
    logged_in.post("/routines/1/edit", data=routine_data(
        exercise_name=["Plank", "Bench press"], sets=["3", "4"], reps=["", "8"], minutes=["1", ""]))
    assert [e.name for e in Routine.for_user(1)[0].exercises()] == ["Plank", "Bench press"]
