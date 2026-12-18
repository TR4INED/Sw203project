"""FR-22: log body measurements per date and chart the trend."""
from datetime import date, timedelta

import pytest

from models.measurement import Measurement
from models.user import User

TODAY = date.today().isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()


def add_entry(day=YESTERDAY, weight=72.0, waist=80.0, user_id=1):
    return Measurement.create(user_id, day, weight, waist)


# ------------------------------------------------------------- main flow
def test_logging_measurements_saves_them_and_shows_them(logged_in):
    response = logged_in.post("/measurements/new", data={
        "date": TODAY, "weight": "72.5", "waist": "80", "chest": "101", "hips": "96",
        "notes": "Morning, before breakfast"}, follow_redirects=True)
    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert "Body measurements saved." in page
    assert "72.5 kg" in page and "80 cm" in page and "Morning, before breakfast" in page

    entry = Measurement.for_user_on(1, TODAY)[0]
    assert (entry.weight_kg, entry.waist_cm, entry.chest_cm, entry.hips_cm) == (72.5, 80.0, 101.0, 96.0)


def test_the_three_circumferences_are_optional(logged_in):
    response = logged_in.post("/measurements/new", data={"date": TODAY, "weight": "70"},
                              follow_redirects=True)
    assert "Body measurements saved." in response.get_data(as_text=True)
    entry = Measurement.for_user_on(1, TODAY)[0]
    assert entry.weight_kg == 70 and entry.waist_cm is None and not entry.has_circumferences()


def test_the_chart_shows_the_trend_and_the_change(logged_in):
    add_entry(day="2026-12-01", weight=73.0)
    add_entry(day="2026-12-08", weight=72.0)
    page = logged_in.get("/measurements").get_data(as_text=True)
    assert "2 entries from 2026-12-01 to 2026-12-08" in page
    assert "73 kg to 72 kg (down 1 kg)" in page
    assert "Lowest 72 kg on 2026-12-08" in page


def test_the_chart_can_show_another_measurement(logged_in):
    add_entry(day="2026-12-01", weight=73.0, waist=84.0)
    add_entry(day="2026-12-08", weight=72.0, waist=82.0)
    page = logged_in.get("/measurements?metric=waist_cm").get_data(as_text=True)
    assert "Waist trend" in page and "84 cm to 82 cm" in page


def test_an_empty_page_explains_that_nothing_is_logged(logged_in):
    page = logged_in.get("/measurements").get_data(as_text=True)
    assert "You have not logged any body measurements yet." in page
    assert "No weight has been recorded yet." in page


# --------------------------------------------------------- alternate flows
def test_a_second_entry_for_the_same_date_is_refused(logged_in):
    add_entry(day=TODAY)
    response = logged_in.post("/measurements/new", data={"date": TODAY, "weight": "71"})
    assert response.status_code == 400
    assert f"You already logged measurements for {TODAY}." in response.get_data(as_text=True)
    assert len(Measurement.for_user_on(1, TODAY)) == 1


def test_a_missing_or_impossible_weight_is_refused(logged_in):
    response = logged_in.post("/measurements/new", data={"date": TODAY})
    assert response.status_code == 400
    assert "Weight (kg) is required." in response.get_data(as_text=True)

    response = logged_in.post("/measurements/new", data={"date": TODAY, "weight": "5"})
    assert response.status_code == 400
    assert "Weight (kg) must be at least 20." in response.get_data(as_text=True)


def test_a_future_date_is_refused(logged_in):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    response = logged_in.post("/measurements/new", data={"date": tomorrow, "weight": "72"})
    assert response.status_code == 400
    assert "Measurement date cannot be in the future." in response.get_data(as_text=True)


def test_an_unreadable_date_is_refused(logged_in):
    response = logged_in.post("/measurements/new", data={"date": "10/12/2026", "weight": "72"})
    assert response.status_code == 400
    assert "Measurement date is not valid" in response.get_data(as_text=True)


def test_a_waist_outside_the_range_is_refused(logged_in):
    response = logged_in.post("/measurements/new", data={"date": TODAY, "weight": "72", "waist": "1"})
    assert response.status_code == 400
    assert "Waist (cm) must be at least 20." in response.get_data(as_text=True)


def test_notes_that_are_too_long_are_refused(logged_in):
    response = logged_in.post("/measurements/new",
                              data={"date": TODAY, "weight": "72", "notes": "x" * 201})
    assert response.status_code == 400
    assert "Notes must be at most 200 characters." in response.get_data(as_text=True)


def test_another_users_entry_cannot_be_edited_or_deleted(client, auth):
    auth.register()                                          # user 1
    User.create("Sara Demo", "sara@example.com", "Passw0rd1")  # user 2
    theirs = add_entry(user_id=2)
    auth.login()

    page = client.get(f"/measurements/{theirs.measurement_id}/edit", follow_redirects=True).get_data(as_text=True)
    assert "That measurement entry was not found." in page
    page = client.get(f"/measurements/{theirs.measurement_id}/delete", follow_redirects=True).get_data(as_text=True)
    assert "That measurement entry was not found." in page
    client.post(f"/measurements/{theirs.measurement_id}/delete")
    assert Measurement.get(theirs.measurement_id) is not None


def test_an_entry_that_does_not_exist_is_reported(logged_in):
    page = logged_in.get("/measurements/999/edit", follow_redirects=True).get_data(as_text=True)
    assert "That measurement entry was not found." in page


def test_an_entry_can_be_edited(logged_in):
    entry = add_entry()
    page = logged_in.get(f"/measurements/{entry.measurement_id}/edit").get_data(as_text=True)
    assert 'value="72"' in page and 'value="80"' in page

    response = logged_in.post(f"/measurements/{entry.measurement_id}/edit",
                              data={"date": entry.date, "weight": "71.5", "waist": "79"},
                              follow_redirects=True)
    assert "Body measurements updated." in response.get_data(as_text=True)
    updated = Measurement.get(entry.measurement_id)
    assert (updated.weight_kg, updated.waist_cm) == (71.5, 79.0)


def test_editing_onto_a_date_that_is_taken_is_refused(logged_in):
    add_entry(day="2026-12-01", weight=73.0)
    second = add_entry(day="2026-12-08", weight=72.0)
    response = logged_in.post(f"/measurements/{second.measurement_id}/edit",
                              data={"date": "2026-12-01", "weight": "72"})
    assert response.status_code == 400
    assert "Another entry already exists for 2026-12-01." in response.get_data(as_text=True)


def test_an_entry_can_be_deleted_after_confirmation(logged_in):
    entry = add_entry()
    page = logged_in.get(f"/measurements/{entry.measurement_id}/delete").get_data(as_text=True)
    assert "Delete this measurement entry?" in page
    response = logged_in.post(f"/measurements/{entry.measurement_id}/delete", follow_redirects=True)
    assert "Measurement entry deleted." in response.get_data(as_text=True)
    assert Measurement.get(entry.measurement_id) is None


def test_an_invalid_metric_flashes_and_falls_back(logged_in):
    page = logged_in.get("/measurements?metric=speed", follow_redirects=True).get_data(as_text=True)
    assert "Choose a measurement to chart: weight, waist, chest or hips." in page
    assert "Weight trend" in page


# ------------------------------------------------------------ storage failures
def test_a_read_failure_on_the_list_page_is_reported(logged_in, monkeypatch):
    def broken(user_id):
        raise OSError("cannot read the file")

    monkeypatch.setattr(Measurement, "for_user", staticmethod(broken))
    page = logged_in.get("/measurements").get_data(as_text=True)
    assert "Your body measurements are temporarily unavailable." in page


def test_a_read_failure_before_saving_is_reported(logged_in, monkeypatch):
    def broken(user_id, day):
        raise OSError("cannot read the file")

    monkeypatch.setattr(Measurement, "for_user_on", staticmethod(broken))
    response = logged_in.post("/measurements/new", data={"date": TODAY, "weight": "72"})
    assert response.status_code == 500
    assert "Your measurements could not be read." in response.get_data(as_text=True)


def test_a_write_failure_keeps_the_previous_data(logged_in, monkeypatch):
    entry = add_entry()

    def broken(*args, **kwargs):
        raise OSError("cannot write the file")

    monkeypatch.setattr(Measurement, "create", staticmethod(broken))
    response = logged_in.post("/measurements/new", data={"date": TODAY, "weight": "70"})
    assert response.status_code == 500
    assert "The measurements could not be saved." in response.get_data(as_text=True)

    monkeypatch.setattr(Measurement, "save", broken)
    response = logged_in.post(f"/measurements/{entry.measurement_id}/edit",
                              data={"date": entry.date, "weight": "99"})
    assert response.status_code == 500
    assert "Your previous values were kept." in response.get_data(as_text=True)
    assert Measurement.get(entry.measurement_id).weight_kg == 72.0


def test_a_delete_failure_is_reported(logged_in, monkeypatch):
    entry = add_entry()

    def broken(self):
        raise OSError("cannot write the file")

    monkeypatch.setattr(Measurement, "delete", broken)
    page = logged_in.post(f"/measurements/{entry.measurement_id}/delete",
                          follow_redirects=True).get_data(as_text=True)
    assert "The measurement entry could not be deleted." in page
    assert Measurement.get(entry.measurement_id) is not None


# ------------------------------------------------------------------ access
def test_the_measurements_pages_require_login(client):
    for path in ("/measurements", "/measurements/new", "/measurements/1/edit", "/measurements/1/delete"):
        response = client.get(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]


# ------------------------------------------------------------- imperial units
def test_the_measurements_page_shows_pounds_and_inches(logged_in):
    logged_in.post("/profile", data={"name": "Test User", "units": "imperial"})
    Measurement.create(1, "2026-12-10", 72.0, 80.0)
    page = logged_in.get("/measurements").get_data(as_text=True)
    assert "158.7 lb" in page and "31.5 in" in page


def test_the_measurement_form_asks_in_the_users_units(logged_in):
    logged_in.post("/profile", data={"name": "Test User", "units": "imperial"})
    page = logged_in.get("/measurements/new").get_data(as_text=True)
    assert "Weight (lb)" in page and "Waist (in, optional)" in page


def test_measurements_are_logged_in_pounds_and_stored_in_kilograms(logged_in):
    logged_in.post("/profile", data={"name": "Test User", "units": "imperial"})
    logged_in.post("/measurements/new", data={"date": TODAY, "weight": "154", "waist": "31.5"})
    entry = Measurement.for_user_on(1, TODAY)[0]
    assert entry.weight_kg == pytest.approx(69.9, abs=0.1)
    assert entry.waist_cm == pytest.approx(80.0, abs=0.1)
