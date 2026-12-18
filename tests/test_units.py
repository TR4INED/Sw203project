"""FR-21: choose metric or imperial units, and see every measurement in that system."""
import pytest

from models.user import User
from services import units


# --------------------------------------------------------------- the helper
def test_weight_converts_both_ways():
    assert units.to_kg(154, "imperial") == pytest.approx(69.85, abs=0.01)
    assert units.from_kg(72, "imperial") == pytest.approx(158.73, abs=0.01)
    assert units.to_kg(72, "metric") == 72
    assert units.from_kg(72, "metric") == 72


def test_length_and_distance_convert_both_ways():
    assert units.to_cm(70, "imperial") == pytest.approx(177.8)
    assert units.from_cm(178, "imperial") == pytest.approx(70.08, abs=0.01)
    assert units.from_km(5, "imperial") == pytest.approx(3.11, abs=0.01)
    assert units.to_km(3.1, "imperial") == pytest.approx(4.99, abs=0.01)


def test_an_unknown_system_is_metric():
    assert units.normalise("furlongs") == "metric"
    assert units.normalise(None) == "metric"
    assert units.normalise("IMPERIAL") == "imperial"
    assert units.label("weight", "") == "kg"


def test_values_are_formatted_in_both_systems():
    assert units.format_weight(72, "metric") == "72 kg"
    assert units.format_weight(72, "imperial") == "158.7 lb"
    assert units.format_length(80, "metric") == "80 cm"
    assert units.format_length(80, "imperial") == "31.5 in"
    assert units.format_distance(5, "imperial") == "3.1 mi"
    assert units.format_height(178, "metric") == "178 cm"
    assert units.format_height(177.8, "imperial") == "5 ft 10 in"
    assert units.format_weight(None, "metric") == ""


def test_height_in_inches_rolls_over_to_the_next_foot():
    # 71.6 inches is 5 feet 11.6 inches, which is still five feet; 71.99 rounds up to six.
    assert units.format_height(182.8, "imperial") == "6 ft 0 in"
    assert units.format_height(170.0, "imperial") == "5 ft 6.9 in"


def test_input_ranges_are_given_in_the_users_own_unit():
    assert units.value_range("weight", "metric") == (20, 400)
    assert units.value_range("weight", "imperial") == (44, 880)
    assert units.value_range("length", "imperial") == (8, 118)


# ------------------------------------------------------------- the profile
def test_the_profile_starts_in_metric(logged_in):
    page = logged_in.get("/profile").get_data(as_text=True)
    assert "Height (cm)" in page and "Weight (kg)" in page
    assert 'value="metric" selected' in page


def test_switching_to_imperial_stores_metric_values_and_shows_pounds(logged_in):
    response = logged_in.post("/profile", data={
        "name": "Test User", "units": "imperial", "height_in": "70", "weight_lb": "154"})
    assert response.status_code == 302
    user = User.find_by_email("test@example.com")
    assert user.units == "imperial"
    assert (user.height_cm, user.weight_kg) == (177.8, 69.9)

    page = logged_in.get("/profile").get_data(as_text=True)
    assert "Height (in)" in page and "Weight (lb)" in page
    assert 'value="70"' in page and 'value="154.1"' in page


def test_an_invalid_unit_system_is_refused_and_the_old_one_kept(logged_in):
    response = logged_in.post("/profile", data={"name": "Test User", "units": "furlongs",
                                                "weight_kg": "70"})
    assert response.status_code == 400
    assert "Choose a valid unit system: metric or imperial." in response.get_data(as_text=True)
    assert User.find_by_email("test@example.com").units == "metric"


def test_an_imperial_value_outside_the_range_is_refused(logged_in):
    response = logged_in.post("/profile", data={"name": "Test User", "units": "imperial",
                                                "weight_lb": "10"})
    assert response.status_code == 400
    assert "Weight (lb) must be at least 44" in response.get_data(as_text=True)


def test_switching_system_keeps_the_measurement_it_does_not_show(logged_in):
    logged_in.post("/profile", data={"name": "Test User", "units": "metric", "weight_kg": "80",
                                     "height_cm": "180"})
    logged_in.post("/profile", data={"name": "Test User", "units": "imperial", "weight_lb": "176"})
    user = User.find_by_email("test@example.com")
    assert user.weight_kg == pytest.approx(79.8, abs=0.1)
    assert user.height_cm == 180.0  # the imperial form did not carry a height, so it stayed


def test_a_failed_profile_save_keeps_the_unit_system(logged_in, monkeypatch):
    def broken(self, **fields):
        raise OSError("cannot write the file")

    monkeypatch.setattr(User, "update_profile", broken)
    response = logged_in.post("/profile", data={"name": "Test User", "units": "imperial",
                                                "weight_lb": "154"})
    assert response.status_code == 500
    assert "The profile could not be saved" in response.get_data(as_text=True)
    assert User.find_by_email("test@example.com").units == "metric"
