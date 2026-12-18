"""Integration: the application factory, its configurations and the navigation."""
import os

import pytest

from app import create_app
from config import DEFAULT_SECRET_KEY, get_config


def test_the_testing_configuration_gives_every_app_its_own_folder():
    first = create_app("testing")
    second = create_app("testing")
    assert first.config["DATA_DIR"] != second.config["DATA_DIR"]
    assert os.path.isdir(first.config["DATA_DIR"])
    assert first.config["ENVIRONMENT"] == "testing" and first.config["TESTING"] is True


def test_two_apps_do_not_share_data():
    first = create_app("testing")
    second = create_app("testing")
    first.extensions["repositories"].users.add("Only Here", "only@example.com", "hash")
    assert second.extensions["repositories"].users.find_by_email("only@example.com") is None


def test_the_dictionary_call_style_still_builds_an_app(tmp_path):
    app = create_app({"TESTING": True, "SECRET_KEY": "a-key", "DATA_DIR": str(tmp_path)})
    assert app.config["DATA_DIR"] == str(tmp_path)
    assert app.config["SECRET_KEY"] == "a-key"


def test_an_unknown_configuration_name_raises_with_the_valid_ones():
    with pytest.raises(ValueError) as error:
        get_config("staging")
    assert "development" in str(error.value) and "production" in str(error.value)


def test_production_refuses_the_development_secret(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.setenv("SECRET_KEY", DEFAULT_SECRET_KEY)
    with pytest.raises(RuntimeError):
        create_app("production")


def test_production_starts_with_a_real_secret(monkeypatch, tmp_path):
    monkeypatch.setenv("SECRET_KEY", "a-real-production-secret")
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    app = create_app("production")
    assert app.config["ENVIRONMENT"] == "production"
    assert app.config["DEBUG"] is False


def test_environment_settings_win_over_the_configuration_class(monkeypatch, tmp_path):
    monkeypatch.setenv("SECRET_KEY", "from-the-environment")
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    app = create_app("development")
    assert app.config["SECRET_KEY"] == "from-the-environment"
    assert app.config["DATA_DIR"] == str(tmp_path)


def test_app_config_selects_the_configuration(monkeypatch):
    monkeypatch.setenv("APP_CONFIG", "testing")
    app = create_app()
    assert app.config["CONFIG_NAME"] == "testing"


def test_the_development_configuration_points_at_the_repository_data_folder():
    app = create_app("development")
    assert app.config["DATA_DIR"].endswith("data")
    assert app.config["DEBUG"] is True


def test_the_navigation_holds_every_domain_in_order(app):
    labels = [label for _, label, _ in app.config["NAV"]]
    endpoints = [endpoint for _, _, endpoint in app.config["NAV"]]
    assert labels == ["Dashboard", "Daily summary", "Workouts", "Routines", "Meals", "Progress",
                      "Goals", "Measurements", "Shared routines", "Calculators", "Export", "Profile"]
    assert endpoints == ["auth.dashboard", "summary.summary", "tracker.history", "routine.index",
                         "meal.view_meals", "progress.index", "goal.index", "measurement.index",
                         "sharing.index", "calculator.index", "export.index", "auth.profile"]
    assert [order for order, _, _ in app.config["NAV"]] == sorted(order for order, _, _ in app.config["NAV"])


def test_every_navigation_endpoint_is_a_real_route(app):
    endpoints = {rule.endpoint for rule in app.url_map.iter_rules()}
    for _, _, endpoint in app.config["NAV"]:
        assert endpoint in endpoints


def test_the_domain_packages_are_registered_in_order(app):
    from controllers import DOMAINS
    assert DOMAINS == ("auth", "workouts", "meals", "goals", "progress", "routines", "sharing",
                       "summary", "measurements", "calculators", "export")
    assert len(app.blueprints) == len(DOMAINS)


def test_the_unit_filters_are_installed(app):
    for name in ("unit_weight", "unit_height", "unit_length", "unit_distance",
                 "unit_weight_number", "unit_height_number", "unit_length_number"):
        assert name in app.jinja_env.filters
