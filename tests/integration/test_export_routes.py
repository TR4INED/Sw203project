"""Integration: the export routes, driven through the test client."""
import csv
import io
from datetime import date

from models.measurement import Measurement
from models.workout import Workout

TODAY = date.today().isoformat()


# --------------------------------------------------------------- route tests
def test_route_export_index(busy_member, flow):
    page = flow.get("/export", expect="Export your records")
    assert "Workouts" in page and "Body measurements" in page


def test_route_export_download(busy_member):
    response = busy_member.get("/export/download")
    assert response.status_code == 200
    assert response.headers["Content-Disposition"] == \
        f'attachment; filename="health-tracker-export-{TODAY}.csv"'
    rows = list(csv.DictReader(io.StringIO(response.get_data(as_text=True))))
    assert {row["record_type"] for row in rows} >= {"workout", "meal", "goal", "routine", "measurement"}


# ---------------------------------------------------------------- main flow
def test_the_download_holds_only_the_signed_in_users_records(member, neighbour, flow):
    Workout.create(1, "Running", TODAY, 30, "medium")
    Workout.create(neighbour.user_id, "Swimming", TODAY, 20, "low")
    text = member.get("/export/download").get_data(as_text=True)
    assert "Running" in text and "Swimming" not in text


# ---------------------------------------------------------- alternate flows
def test_a_read_failure_is_reported_on_both_routes(member, flow, broken):
    broken(Workout, "for_user")
    flow.get("/export", expect="the export cannot be prepared right now")
    response = member.get("/export/download")
    assert response.status_code == 302 and response.headers["Location"].endswith("/export")
    flow.get("/export", expect="the export cannot be prepared right now")


def test_an_empty_export_is_a_header_only_file(member):
    text = member.get("/export/download").get_data(as_text=True)
    assert text.strip() == "record_type,record_id,date,field,value,unit"


def test_a_measurement_in_pounds_is_written_in_pounds(member, flow):
    flow.post("/profile", {"name": "Test User", "units": "imperial", "weight_lb": "154"})
    Measurement.create(1, TODAY, 72.0, 80.0)
    text = member.get("/export/download").get_data(as_text=True)
    assert "measurement,1" in text and ",158.7,lb" in text
