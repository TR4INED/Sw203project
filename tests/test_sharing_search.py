"""FR-23: search and filter the shared routines by title and creator."""
from models.routine import Routine
from models.user import User


def publish(user_id, title):
    routine = Routine.create(user_id, title, "", [{"name": "Bench press", "sets": 3, "reps": 10}])
    routine.set_published(True)
    return routine


def two_creators(client, auth):
    """user 1 is the signed-in user; user 2 and user 3 have published routines."""
    auth.register()
    User.create("Sara Demo", "sara@example.com", "Passw0rd1")     # user 2
    User.create("Omar Demo", "omar@example.com", "Passw0rd1")     # user 3
    publish(2, "Beginner full body")
    publish(2, "Push day")
    publish(3, "Leg day")
    publish(3, "Full body at home")
    publish(1, "My own full body")
    auth.login()


def test_a_title_search_keeps_only_matching_routines(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?q=full body").get_data(as_text=True)
    assert "Beginner full body" in page and "Full body at home" in page
    assert "Push day" not in page and "Leg day" not in page


def test_a_title_search_ignores_case_and_surrounding_spaces(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?q=%20FULL%20BODY%20").get_data(as_text=True)
    assert "Beginner full body" in page and "Full body at home" in page


def test_a_title_search_never_returns_the_users_own_routine(client, auth):
    two_creators(client, auth)
    # The user's own routine is in their own list further up the page; the shared
    # collection below it must stay empty for a search that only matches their own.
    page = client.get("/shared?q=My own").get_data(as_text=True)
    assert "No published routines match this search." in page
    assert "0 published routine(s) match" in page


def test_the_creator_filter_keeps_one_users_routines(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?creator=3").get_data(as_text=True)
    assert "Leg day" in page and "Full body at home" in page
    assert "Beginner full body" not in page and "Push day" not in page


def test_the_search_and_the_creator_filter_combine(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?q=full&creator=2").get_data(as_text=True)
    assert "Beginner full body" in page
    assert "Full body at home" not in page and "Push day" not in page


def test_the_creator_menu_lists_everyone_who_published(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?q=leg").get_data(as_text=True)
    assert "Sara Demo" in page and "Omar Demo" in page


def test_a_search_with_no_match_says_so_and_offers_to_clear_it(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?q=does%20not%20exist").get_data(as_text=True)
    assert "No published routines match this search." in page
    assert "Clear" in page
    assert "0 published routine(s) match" in page


def test_the_count_of_matches_is_shown(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?creator=2").get_data(as_text=True)
    assert "2 published routine(s) match" in page


def test_an_invalid_creator_filter_flashes_and_shows_everything(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?creator=everyone", follow_redirects=True).get_data(as_text=True)
    assert "Choose a creator from the list to filter the shared routines." in page
    assert "Beginner full body" in page and "Leg day" in page


def test_an_unknown_creator_shows_the_empty_state(client, auth):
    two_creators(client, auth)
    page = client.get("/shared?creator=99").get_data(as_text=True)
    assert "No published routines match this search." in page


def test_a_search_read_failure_is_reported(client, auth, monkeypatch):
    two_creators(client, auth)

    def broken(user_id, search=None, creator_id=None):
        raise OSError("cannot read the file")

    monkeypatch.setattr(Routine, "published_by_others", staticmethod(broken))
    page = client.get("/shared?q=full").get_data(as_text=True)
    assert "The shared routines could not be retrieved." in page
