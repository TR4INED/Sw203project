"""The route inventory: every URL rule is listed, has a named test, and answers.

This is the test that fails when a route is added later with no test: the inventory must
be extended, a `test_route_<endpoint>` test must exist for it, and the route must answer
an anonymous visitor with a page, a redirect to the login page, or a 400 for an empty
form.
"""
import re
from pathlib import Path

import pytest

# endpoint -> the HTTP methods it answers. Adding a route without adding it here fails
# test_every_rule_is_in_the_inventory.
INVENTORY = {
    "auth.home": {"GET"},
    "auth.register": {"GET", "POST"},
    "auth.login": {"GET", "POST"},
    "auth.logout": {"POST"},
    "auth.dashboard": {"GET"},
    "auth.profile": {"GET", "POST"},
    "summary.summary": {"GET"},
    "tracker.history": {"GET"},
    "tracker.add_workout": {"GET", "POST"},
    "tracker.edit_workout": {"GET", "POST"},
    "tracker.delete_workout": {"GET", "POST"},
    "routine.index": {"GET"},
    "routine.create": {"GET", "POST"},
    "routine.detail": {"GET"},
    "routine.edit": {"GET", "POST"},
    "routine.delete": {"GET", "POST"},
    "meal.view_meals": {"GET"},
    "meal.add_meal": {"GET", "POST"},
    "meal.set_target": {"POST"},
    "meal.edit_meal": {"GET", "POST"},
    "meal.delete_meal": {"GET", "POST"},
    "meal.delete_item": {"POST"},
    "progress.index": {"GET"},
    "goal.index": {"GET"},
    "goal.create": {"GET", "POST"},
    "goal.edit": {"GET", "POST"},
    "goal.change_status": {"POST"},
    "sharing.index": {"GET"},
    "sharing.detail": {"GET"},
    "sharing.publish": {"POST"},
    "sharing.unpublish": {"POST"},
    "sharing.copy": {"POST"},
    "measurement.index": {"GET"},
    "measurement.create": {"GET", "POST"},
    "measurement.edit": {"GET", "POST"},
    "measurement.delete": {"GET", "POST"},
    "calculator.index": {"GET", "POST"},
    "export.index": {"GET"},
    "export.download": {"GET"},
}

# The routes that exist for the static files and for Flask itself, not for a domain.
NOT_A_DOMAIN_ROUTE = {"static"}


def app_rules(app):
    return [rule for rule in app.url_map.iter_rules() if rule.endpoint not in NOT_A_DOMAIN_ROUTE]


def route_tests():
    """Every test function named test_route_... in the domain modules of this package."""
    names = set()
    for path in Path(__file__).parent.glob("test_*_routes.py"):
        names.update(re.findall(r"^def (test_route_\w+)\(", path.read_text(), re.M))
    return names


def url_for_rule(rule):
    """The rule's URL with a plausible value in every placeholder."""
    return re.sub(r"<[^<>]+>", "1", rule.rule)


def test_every_rule_is_in_the_inventory(app):
    for rule in app_rules(app):
        assert rule.endpoint in INVENTORY, f"new route with no inventory entry: {rule.endpoint}"
        methods = set(rule.methods) - {"HEAD", "OPTIONS"}
        assert methods == INVENTORY[rule.endpoint], f"methods changed for {rule.endpoint}"


def test_the_inventory_has_no_stale_entries(app):
    endpoints = {rule.endpoint for rule in app_rules(app)}
    assert set(INVENTORY) - endpoints == set()


def test_the_inventory_has_the_expected_size(app):
    assert len(app_rules(app)) == 39
    assert len(INVENTORY) == 39
    assert len(app.blueprints) == 11


def test_every_route_has_a_route_test():
    tests = route_tests()
    missing = [endpoint for endpoint in INVENTORY
               if f"test_route_{endpoint.replace('.', '_')}" not in tests]
    assert not missing, "routes with no test_route_ test: " + ", ".join(sorted(missing))


def test_there_is_no_route_test_without_a_route():
    tests = route_tests()
    expected = {f"test_route_{endpoint.replace('.', '_')}" for endpoint in INVENTORY}
    assert tests - expected == set()


@pytest.mark.parametrize("endpoint", sorted(INVENTORY))
def test_every_route_answers_an_anonymous_visitor(app, endpoint):
    """A route answers with a page, a redirect to the login page, or a 400 for an empty form."""
    rule = next(rule for rule in app.url_map.iter_rules() if rule.endpoint == endpoint)
    client = app.test_client()
    url = url_for_rule(rule)
    if "GET" in INVENTORY[endpoint]:
        response = client.get(url)
        assert response.status_code in (200, 302), f"GET {url} returned {response.status_code}"
        if response.status_code == 302:
            assert "/login" in response.headers["Location"], f"GET {url} did not ask for a login"
    if "POST" in INVENTORY[endpoint]:
        response = client.post(url, data={})
        assert response.status_code in (302, 400), f"POST {url} returned {response.status_code}"
        if response.status_code == 302:
            assert "/login" in response.headers["Location"], f"POST {url} did not ask for a login"


def test_the_static_files_are_served(app):
    response = app.test_client().get("/static/style.css")
    assert response.status_code == 200
