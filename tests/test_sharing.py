from datetime import date

from models.routine import Routine
from models.routine_exercise import RoutineExercise
from models.user import User

TODAY = date.today().isoformat()


def make_routine(user_id=1, title="Push day", published=False):
    routine = Routine.create(user_id, title, "Chest and shoulders",
                             [{"name": "Bench press", "sets": 4, "reps": 8},
                              {"name": "Overhead press", "sets": 3, "reps": 10}])
    if published:
        routine.set_published(True)
    return routine


# ------------------------------------------------------------------ FR-18
def test_owner_can_publish_and_unpublish_a_routine(logged_in):
    routine = make_routine()
    page = logged_in.post(f"/shared/{routine.routine_id}/publish", follow_redirects=True).get_data(as_text=True)
    assert "is now published in the shared routines." in page
    published = Routine.get(routine.routine_id)
    assert published.is_published is True and published.published_on == TODAY

    page = logged_in.post(f"/shared/{routine.routine_id}/unpublish", follow_redirects=True).get_data(as_text=True)
    assert "is no longer published." in page
    assert Routine.get(routine.routine_id).is_published is False


def test_publishing_someone_elses_routine_is_denied(logged_in):
    routine = make_routine(user_id=2, title="Sara's routine")
    page = logged_in.post(f"/shared/{routine.routine_id}/publish", follow_redirects=True).get_data(as_text=True)
    assert "not yours to publish" in page
    assert Routine.get(routine.routine_id).is_published is False


def test_a_routine_without_exercises_cannot_be_published(logged_in):
    routine = Routine.create(1, "Empty routine", "")
    page = logged_in.post(f"/shared/{routine.routine_id}/publish", follow_redirects=True).get_data(as_text=True)
    assert "It needs a title and at least one exercise." in page
    assert Routine.get(routine.routine_id).is_published is False


def test_publishing_twice_is_reported_without_changing_anything(logged_in):
    routine = make_routine(published=True)
    page = logged_in.post(f"/shared/{routine.routine_id}/publish", follow_redirects=True).get_data(as_text=True)
    assert "That routine is already published." in page


def test_unpublishing_a_routine_that_is_not_published_is_reported(logged_in):
    routine = make_routine()
    page = logged_in.post(f"/shared/{routine.routine_id}/unpublish", follow_redirects=True).get_data(as_text=True)
    assert "That routine is not published." in page


# ------------------------------------------------------------------ FR-19
def test_shared_collection_lists_published_routines_of_other_users(client, auth):
    auth.register()                                            # user 1: Test User
    User.create("Sara Demo", "sara@example.com", "Passw0rd1")   # user 2: the routine's owner
    published = make_routine(user_id=2, title="Beginner full body", published=True)
    make_routine(user_id=2, title="Secret routine")
    auth.login()
    page = client.get("/shared").get_data(as_text=True)
    assert "Beginner full body" in page and "Secret routine" not in page
    assert "Sara Demo" in page                       # the creator is shown
    assert f"/shared/{published.routine_id}" in page


def test_shared_collection_empty_state(client, auth):
    make_routine(user_id=2, title="Not published yet")
    auth.register_and_login()
    assert "No published routines are available yet." in client.get("/shared").get_data(as_text=True)


def test_a_published_routine_can_be_viewed_with_its_exercises(client, auth):
    routine = make_routine(user_id=2, published=True)
    auth.register_and_login()
    page = client.get(f"/shared/{routine.routine_id}").get_data(as_text=True)
    assert "Push day" in page and "Bench press" in page and "Overhead press" in page
    assert "4 sets x 8 reps" in page


def test_an_unpublished_or_missing_routine_is_reported_as_unavailable(client, auth):
    routine = make_routine(user_id=2, published=False)
    auth.register_and_login()
    page = client.get(f"/shared/{routine.routine_id}", follow_redirects=True).get_data(as_text=True)
    assert "That routine is not available." in page
    page = client.get("/shared/999", follow_redirects=True).get_data(as_text=True)
    assert "That routine is not available." in page


def test_unpublishing_removes_the_routine_from_the_collection(client, auth):
    routine = make_routine(user_id=2, title="Beginner full body", published=True)
    routine.set_published(False)
    auth.register_and_login()
    assert "Beginner full body" not in client.get("/shared").get_data(as_text=True)


# ------------------------------------------------------------------ FR-20
def test_saving_a_copy_creates_an_independent_routine(client, auth):
    original = make_routine(user_id=2, published=True)
    auth.register_and_login()
    page = client.post(f"/shared/{original.routine_id}/copy", follow_redirects=True).get_data(as_text=True)
    assert "was saved to your routines" in page
    copies = Routine.for_user(1)
    assert len(copies) == 1
    copy = copies[0]
    assert copy.title == "Push day" and copy.user_id == 1
    assert copy.copied_from_routine_id == original.routine_id
    assert copy.is_published is False
    assert [e.name for e in copy.exercises()] == ["Bench press", "Overhead press"]
    assert copy.exercise_count() == 2

    copy.title = "My push day"
    copy.save()
    assert Routine.get(original.routine_id).title == "Push day"
    assert [e.name for e in Routine.get(original.routine_id).exercises()] == ["Bench press", "Overhead press"]


def test_a_second_copy_of_the_same_routine_is_refused(client, auth):
    original = make_routine(user_id=2, published=True)
    auth.register_and_login()
    client.post(f"/shared/{original.routine_id}/copy")
    page = client.post(f"/shared/{original.routine_id}/copy", follow_redirects=True).get_data(as_text=True)
    assert "You already saved a copy of this routine." in page
    assert len(Routine.for_user(1)) == 1


def test_copying_your_own_routine_is_refused(logged_in):
    routine = make_routine(user_id=1, published=True)
    page = logged_in.post(f"/shared/{routine.routine_id}/copy", follow_redirects=True).get_data(as_text=True)
    assert "This is your own routine, so there is nothing to copy." in page
    assert len(Routine.for_user(1)) == 1


def test_copying_an_unpublished_routine_is_refused(client, auth):
    routine = make_routine(user_id=2, published=False)
    auth.register_and_login()
    page = client.post(f"/shared/{routine.routine_id}/copy", follow_redirects=True).get_data(as_text=True)
    assert "That shared routine is no longer available" in page
    assert Routine.for_user(1) == []


def test_the_browse_page_marks_a_saved_copy(client, auth):
    original = make_routine(user_id=2, published=True)
    auth.register_and_login()
    client.post(f"/shared/{original.routine_id}/copy")
    page = client.get("/shared").get_data(as_text=True)
    assert "Copy saved" in page


def test_shared_pages_require_login(client):
    for path in ("/shared", "/shared/1"):
        response = client.get(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]
    for path in ("/shared/1/publish", "/shared/1/unpublish", "/shared/1/copy"):
        response = client.post(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]
