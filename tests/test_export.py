"""FR-24: export the signed-in user's own records as one CSV file."""
import csv
import io
from datetime import date

from models.goal import Goal
from models.meal import Meal
from models.measurement import Measurement
from models.routine import Routine
from models.user import User
from models.workout import Workout

TODAY = date.today().isoformat()


def add_records(user_id=1):
    Workout.create(user_id, "Running", TODAY, 30, "medium", None, "Morning jog", 352.8)
    meal = Meal.create(user_id, TODAY, "lunch")
    from models.food_item import FoodItem
    FoodItem.create(meal.meal_id, "Rice", "1.5", "cup", "320")
    Goal.create(user_id, "workout_count", 4, TODAY, TODAY)
    Routine.create(user_id, "Push day", "Chest and shoulders",
                   [{"name": "Bench press", "sets": 4, "reps": 8}])
    Measurement.create(user_id, TODAY, 72.0, 80.0, 101.0, 96.0)


def read_rows(text):
    return list(csv.DictReader(io.StringIO(text)))


# -------------------------------------------------------------- the page
def test_the_page_summarises_what_the_file_will_hold(logged_in):
    add_records()
    page = logged_in.get("/export").get_data(as_text=True)
    assert "Export your records" in page
    assert "Workouts" in page and "Body measurements" in page
    assert "record_type, record_id, date, field, value, unit" in page
    assert f"health-tracker-export-{TODAY}.csv" in page


def test_the_page_is_empty_state_safe_for_a_new_user(logged_in):
    page = logged_in.get("/export").get_data(as_text=True)
    assert "0 record(s) in the file." in page


# ------------------------------------------------------------ the download
def test_the_download_is_a_csv_file_with_the_expected_header(logged_in):
    add_records()
    response = logged_in.get("/export/download")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert response.headers["Content-Disposition"] == \
        f'attachment; filename="health-tracker-export-{TODAY}.csv"'
    text = response.get_data(as_text=True)
    assert text.splitlines()[0] == "record_type,record_id,date,field,value,unit"


def test_the_file_holds_every_record_type_the_user_owns(logged_in):
    add_records()
    rows = read_rows(logged_in.get("/export/download").get_data(as_text=True))
    types = {row["record_type"] for row in rows}
    assert types == {"workout", "meal", "food_item", "goal", "routine", "routine_exercise", "measurement"}
    assert {"record_type", "record_id", "date", "field", "value", "unit"} == set(rows[0])


def test_the_file_holds_the_record_values(logged_in):
    add_records()
    rows = read_rows(logged_in.get("/export/download").get_data(as_text=True))
    workout_fields = {row["field"]: row["value"] for row in rows if row["record_type"] == "workout"}
    assert workout_fields["activity"] == "Running"
    assert workout_fields["minutes"] == "30"
    assert workout_fields["calories"] == "352.8"
    assert workout_fields["notes"] == "Morning jog"
    food = {row["field"]: row["value"] for row in rows if row["record_type"] == "food_item"}
    assert food["food"] == "Rice" and food["calories"] == "320"


def test_the_file_never_holds_another_users_records(client, auth):
    auth.register()                                             # user 1
    User.create("Sara Demo", "sara@example.com", "Passw0rd1")   # user 2
    Workout.create(1, "Running", TODAY, 30, "medium", None, "", 300)
    Workout.create(2, "Swimming", TODAY, 20, "low", None, "", 150)
    auth.login()
    text = client.get("/export/download").get_data(as_text=True)
    assert "Running" in text
    assert "Swimming" not in text


def test_an_empty_export_is_a_header_only_file(logged_in):
    text = logged_in.get("/export/download").get_data(as_text=True)
    assert text.strip() == "record_type,record_id,date,field,value,unit"


# ------------------------------------------------------- alternate flows
def test_a_read_failure_on_the_page_is_reported(logged_in, monkeypatch):
    def broken(user_id):
        raise OSError("cannot read the file")

    monkeypatch.setattr(Workout, "for_user", staticmethod(broken))
    page = logged_in.get("/export").get_data(as_text=True)
    assert "Your records could not be read, so the export cannot be prepared right now." in page
    assert "Download" not in page


def test_a_read_failure_on_the_download_redirects_with_a_message(logged_in, monkeypatch):
    def broken(user_id):
        raise OSError("cannot read the file")

    monkeypatch.setattr(Meal, "for_user", staticmethod(broken))
    response = logged_in.get("/export/download")
    assert response.status_code == 302 and response.headers["Location"].endswith("/export")
    page = logged_in.get("/export", follow_redirects=True).get_data(as_text=True)
    assert "so the file could not be created." in page


def test_the_export_writes_measurements_in_the_users_units(logged_in):
    logged_in.post("/profile", data={"name": "Test User", "units": "imperial"})
    Measurement.create(1, "2026-12-10", 72.0, 80.0)
    text = logged_in.get("/export/download").get_data(as_text=True)
    assert "measurement,1,2026-12-10,weight,158.7,lb" in text
    assert "measurement,1,2026-12-10,waist,31.5,in" in text


def test_the_export_requires_login(client):
    for path in ("/export", "/export/download"):
        response = client.get(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]
