"""Integration: every sharing route, driven through the test client."""
from models.routine import Routine


def make_routine(user_id=1, title="Push day", published=False):
    routine = Routine.create(user_id, title, "Chest and shoulders",
                             [{"name": "Bench press", "sets": 4, "reps": 8}])
    if published:
        routine.set_published(True)
    return routine


# --------------------------------------------------------------- route tests
def test_route_sharing_index(member, flow, neighbour):
    flow.get("/shared", expect="Shared routines")


def test_route_sharing_detail(member, flow, neighbour):
    theirs = Routine.published()[0]
    flow.get(f"/shared/{theirs.routine_id}", expect="Beginner full body")


def test_route_sharing_publish(member, flow):
    routine = make_routine()
    flow.post(f"/shared/{routine.routine_id}/publish", expect="is now published in the shared routines.")
    assert Routine.get(routine.routine_id).is_published is True


def test_route_sharing_unpublish(member, flow):
    routine = make_routine(published=True)
    flow.post(f"/shared/{routine.routine_id}/unpublish", expect="is no longer published.")
    assert Routine.get(routine.routine_id).is_published is False


def test_route_sharing_copy(member, flow, neighbour):
    theirs = Routine.published()[0]
    flow.post(f"/shared/{theirs.routine_id}/copy", expect="was saved to your routines.")
    assert len(Routine.for_user(1)) == 1


# ---------------------------------------------------------------- main flow
def test_a_copied_routine_is_independent_of_the_original(member, flow, neighbour):
    theirs = Routine.published()[0]
    flow.post(f"/shared/{theirs.routine_id}/copy", expect="was saved to your routines.")
    copy = Routine.for_user(1)[0]
    assert copy.copied_from_routine_id == theirs.routine_id
    assert [exercise.name for exercise in copy.exercises()] == \
        [exercise.name for exercise in theirs.exercises()]


def test_a_copied_routine_is_marked_in_the_collection(member, flow, neighbour):
    theirs = Routine.published()[0]
    flow.post(f"/shared/{theirs.routine_id}/copy")
    flow.get("/shared", expect="Copy saved")


# ---------------------------------------------------------- alternate flows
def test_publishing_another_users_routine_is_refused(member, flow, neighbour):
    theirs = Routine.published()[0]
    flow.post(f"/shared/{theirs.routine_id}/unpublish", expect="not yours to publish.")
    assert Routine.get(theirs.routine_id).is_published is True


def test_a_routine_without_exercises_cannot_be_published(member, flow):
    routine = Routine.create(1, "Empty routine", "")
    flow.post(f"/shared/{routine.routine_id}/publish", expect="It needs a title and at least one exercise.")
    assert Routine.get(routine.routine_id).is_published is False


def test_an_unpublished_routine_of_another_user_is_not_available(member, flow, neighbour):
    theirs = make_routine(user_id=neighbour.user_id, title="Secret routine")
    page = flow.post_and_follow(f"/shared/{theirs.routine_id}/copy")
    assert "That shared routine is no longer available" in page


def test_copying_your_own_routine_is_refused(member, flow):
    mine = make_routine(published=True)
    page = flow.post_and_follow(f"/shared/{mine.routine_id}/copy")
    assert "This is your own routine, so there is nothing to copy." in page


def test_a_second_copy_of_the_same_routine_is_refused(member, flow, neighbour):
    theirs = Routine.published()[0]
    flow.post(f"/shared/{theirs.routine_id}/copy")
    page = flow.post_and_follow(f"/shared/{theirs.routine_id}/copy")
    assert "You already saved a copy of this routine." in page


def test_a_read_failure_on_the_collection_is_reported(member, flow, broken):
    broken(Routine, "for_user")
    flow.get("/shared", expect="The shared routines could not be retrieved.")


def test_a_read_failure_on_one_routine_is_reported(member, flow, neighbour, broken):
    theirs = Routine.published()[0]
    broken(Routine, "get")
    flow.post_and_follow(f"/shared/{theirs.routine_id}/copy",
                         expect="That routine could not be retrieved.")


def test_a_copy_failure_is_reported(member, flow, neighbour, broken):
    theirs = Routine.published()[0]
    broken(Routine, "copy_for")
    page = flow.post_and_follow(f"/shared/{theirs.routine_id}/copy")
    assert "The copy could not be saved. No copy was added to your routines." in page
    assert Routine.for_user(1) == []


def test_a_publish_write_failure_is_reported(member, flow, broken):
    routine = make_routine()
    broken(Routine, "save")
    page = flow.post_and_follow(f"/shared/{routine.routine_id}/publish")
    assert "Its previous publication status was kept." in page
    assert Routine.get(routine.routine_id).is_published is False
