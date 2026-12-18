"""Integration: every measurements route, driven through the test client."""
from datetime import date

from models.measurement import Measurement

TODAY = date.today().isoformat()
FORM = {"date": TODAY, "weight": "72.5", "waist": "80", "chest": "101", "hips": "96"}


# --------------------------------------------------------------- route tests
def test_route_measurement_index(member, flow):
    flow.get("/measurements", expect="Body measurements")


def test_route_measurement_create(member, flow):
    flow.get("/measurements/new", expect="Log body measurements")
    flow.post("/measurements/new", FORM, expect="Body measurements saved.")
    assert len(Measurement.for_user(1)) == 1


def test_route_measurement_edit(member, flow):
    entry = Measurement.create(1, TODAY, 72.5, 80.0)
    flow.get(f"/measurements/{entry.measurement_id}/edit", expect="Edit body measurements")
    flow.post(f"/measurements/{entry.measurement_id}/edit", dict(FORM, weight="71.5"),
              expect="Body measurements updated.")
    assert Measurement.get(entry.measurement_id).weight_kg == 71.5


def test_route_measurement_delete(member, flow):
    entry = Measurement.create(1, TODAY, 72.5, 80.0)
    flow.get(f"/measurements/{entry.measurement_id}/delete", expect="Delete this measurement entry?")
    flow.post(f"/measurements/{entry.measurement_id}/delete", expect="Measurement entry deleted.")
    assert Measurement.get(entry.measurement_id) is None


# ---------------------------------------------------------------- main flow
def test_the_chart_and_the_table_show_the_logged_entries(member, flow):
    Measurement.create(1, "2026-12-01", 73.0, 84.0)
    Measurement.create(1, "2026-12-08", 72.0, 82.0)
    page = flow.get("/measurements")
    assert "2 entries from 2026-12-01 to 2026-12-08" in page
    assert "73 kg" in page and "82 cm" in page


# ---------------------------------------------------------- alternate flows
def test_a_second_entry_for_the_same_date_is_refused(member, flow):
    Measurement.create(1, TODAY, 72.5)
    flow.post("/measurements/new", FORM, status=400,
              expect=f"You already logged measurements for {TODAY}.")
    assert len(Measurement.for_user(1)) == 1


def test_an_invalid_weight_is_refused(member, flow):
    flow.post("/measurements/new", {"date": TODAY, "weight": ""}, status=400,
              expect="Weight (kg) is required.")


def test_another_users_entry_cannot_be_changed(member, flow, neighbour):
    theirs = Measurement.create(neighbour.user_id, TODAY, 60.0)
    flow.post(f"/measurements/{theirs.measurement_id}/edit", FORM, expect="That measurement entry was not found.")
    flow.post(f"/measurements/{theirs.measurement_id}/delete", expect="That measurement entry was not found.")
    assert Measurement.get(theirs.measurement_id) is not None


def test_a_read_failure_is_reported(member, flow, broken):
    broken(Measurement, "for_user")
    flow.get("/measurements", expect="Your body measurements are temporarily unavailable.")


def test_a_write_failure_is_reported(member, flow, broken):
    broken(Measurement, "create")
    flow.post("/measurements/new", FORM, status=500, expect="The measurements could not be saved.")
