"""Fixtures for the integration suite.

Every test in this package drives a route through Flask's `app.test_client()`, so it
exercises the real URL rule, the real controller, the real repository and the real
template. Nothing here calls a controller method directly.

The app, client and auth fixtures come from tests/conftest.py; this file adds a user with
a complete profile, a second user who has published a routine, a user with a week of
records, and small helpers so a test reads as the steps a person takes.
"""
from datetime import date, timedelta

import pytest

from models.food_item import FoodItem
from models.goal import Goal
from models.meal import Meal
from models.measurement import Measurement
from models.routine import Routine
from models.user import User
from models.workout import Workout

TODAY = date.today()
PROFILE = {"name": "Test User", "birth_date": "2000-05-14", "sex": "male",
           "height_cm": "175", "weight_kg": "70", "activity_level": "moderate"}


class Flow:
    """One user's steps against the app, each asserted as it happens."""

    def __init__(self, client):
        self.client = client

    def get(self, path, status=200, expect=None):
        response = self.client.get(path)
        assert response.status_code == status, f"GET {path} returned {response.status_code}"
        page = response.get_data(as_text=True)
        if expect:
            assert expect in page, f"GET {path} did not show {expect!r}"
        return page

    def post(self, path, data=None, status=302, expect=None):
        """Post a form. A redirect is followed when a flash message is expected."""
        response = self.client.post(path, data=data or {})
        assert response.status_code == status, f"POST {path} returned {response.status_code}"
        page = response.get_data(as_text=True)
        if expect and status == 302:
            page = self.client.get(response.headers["Location"]).get_data(as_text=True)
        if expect:
            assert expect in page, f"POST {path} did not show {expect!r}"
        return page

    def post_and_follow(self, path, data=None, expect=None):
        """Post, follow the redirect, and return the page the user lands on."""
        response = self.client.post(path, data=data or {})
        assert response.status_code == 302, f"POST {path} returned {response.status_code}"
        page = self.client.get(response.headers["Location"]).get_data(as_text=True)
        if expect:
            assert expect in page, f"after POST {path} the page did not show {expect!r}"
        return page


@pytest.fixture()
def flow(client):
    return Flow(client)


@pytest.fixture()
def member(client, auth, flow):
    """The signed-in user, with a complete profile."""
    auth.register_and_login()
    flow.post("/profile", PROFILE)
    return client


@pytest.fixture()
def neighbour():
    """A second user who has published one routine."""
    user = User.create("Sara Demo", "sara@example.com", "Passw0rd1")
    routine = Routine.create(user.user_id, "Beginner full body", "Three sessions a week",
                             [{"name": "Squat", "sets": 3, "reps": 10},
                              {"name": "Plank", "sets": 3, "minutes": 1}])
    routine.set_published(True)
    return user


@pytest.fixture()
def busy_member(member):
    """The signed-in user, with a week of workouts, meals, goals, routines and measurements."""
    for offset in range(7):
        day = (TODAY - timedelta(days=offset)).isoformat()
        Workout.create(1, "Running", day, 30, "medium", None, "Morning jog", 352.8)
        meal = Meal.create(1, day, "lunch")
        FoodItem.create(meal.meal_id, "Rice", "1.5", "cup", "320")
    Goal.create(1, "workout_count", 4, (TODAY - timedelta(days=7)).isoformat(), TODAY.isoformat())
    routine = Routine.create(1, "Push day", "Chest and shoulders",
                             [{"name": "Bench press", "sets": 4, "reps": 8}])
    routine.set_published(True)
    for offset in (21, 14, 7, 0):
        Measurement.create(1, (TODAY - timedelta(days=offset)).isoformat(),
                           73.0 - offset / 100.0, 84.0, 101.0, 96.0)
    return member


@pytest.fixture()
def repositories(app):
    """The app's own registry, for a test that has to make one repository call fail."""
    return app.extensions["repositories"]


@pytest.fixture()
def broken(monkeypatch):
    """Make one model query or write fail, to drive the storage-failure paths.

    `broken(Workout, "for_user")` replaces that attribute with one that raises OSError,
    which is the contract every repository keeps and every controller catches.
    """
    def replace(target, name):
        def fail(*args, **kwargs):
            raise OSError("the storage failed")

        monkeypatch.setattr(target, name, staticmethod(fail))

    return replace
