from datetime import date, timedelta

from models.workout import Workout

TODAY = date.today().isoformat()


def workout_data(**overrides):
    data = {"activity": "Running", "date": TODAY, "minutes": "30", "intensity": "medium",
            "reps": "", "notes": ""}
    data.update(overrides)
    return data


def test_record_workout_with_calorie_estimate(logged_in, auth):
    auth.set_weight("70")
    response = logged_in.post("/workouts/new", data=workout_data())
    assert response.status_code == 302
    workouts = Workout.for_user(1)
    assert len(workouts) == 1 and workouts[0].calories == 343.0
    assert "about 343 kcal" in logged_in.get("/workouts").get_data(as_text=True)


def test_no_estimate_without_weight_and_user_is_told(logged_in):
    response = logged_in.post("/workouts/new", data=workout_data(), follow_redirects=True)
    page = response.get_data(as_text=True)
    assert "Add your weight in your profile" in page
    assert Workout.for_user(1)[0].calories is None


def test_no_estimate_for_unsupported_activity(logged_in, auth):
    auth.set_weight("70")
    response = logged_in.post("/workouts/new", data=workout_data(activity="Chess"), follow_redirects=True)
    assert "No calorie estimate is available for this activity." in response.get_data(as_text=True)
    assert Workout.for_user(1)[0].calories is None


def test_missing_fields_are_requested(logged_in):
    response = logged_in.post("/workouts/new", data=workout_data(activity="", minutes=""))
    assert response.status_code == 400
    page = response.get_data(as_text=True)
    assert "Activity name is required." in page and "Duration (minutes) is required." in page
    assert Workout.for_user(1) == []


def test_negative_duration_and_invalid_dates_are_rejected(logged_in):
    page = logged_in.post("/workouts/new", data=workout_data(minutes="-5")).get_data(as_text=True)
    assert "Duration (minutes) must be at least 1." in page
    page = logged_in.post("/workouts/new", data=workout_data(date="31-12-2025")).get_data(as_text=True)
    assert "Workout date is not valid" in page
    future = (date.today() + timedelta(days=3)).isoformat()
    page = logged_in.post("/workouts/new", data=workout_data(date=future)).get_data(as_text=True)
    assert "cannot be in the future" in page
    assert Workout.for_user(1) == []


def test_history_is_newest_first_and_empty_state(logged_in):
    assert "You have not recorded any workouts yet." in logged_in.get("/workouts").get_data(as_text=True)
    older = (date.today() - timedelta(days=2)).isoformat()
    logged_in.post("/workouts/new", data=workout_data(activity="Yoga", date=older))
    logged_in.post("/workouts/new", data=workout_data(activity="Walking"))
    page = logged_in.get("/workouts").get_data(as_text=True)
    assert page.index("Walking") < page.index("Yoga")


def test_history_only_shows_own_workouts(client, auth):
    auth.register_and_login()
    client.post("/workouts/new", data=workout_data(activity="Secret Swim"))
    client.post("/logout")
    auth.register_and_login(name="Other", email="other@example.com")
    assert "Secret Swim" not in client.get("/workouts").get_data(as_text=True)


def test_edit_workout_recalculates_estimate(logged_in, auth):
    auth.set_weight("70")
    logged_in.post("/workouts/new", data=workout_data())
    page = logged_in.get("/workouts/1/edit").get_data(as_text=True)
    assert 'value="Running"' in page
    response = logged_in.post("/workouts/1/edit", data=workout_data(minutes="60"))
    assert response.status_code == 302
    updated = Workout.for_user(1)[0]
    assert updated.minutes == 60 and updated.calories == 686.0


def test_edit_with_invalid_data_keeps_the_old_workout(logged_in):
    logged_in.post("/workouts/new", data=workout_data())
    response = logged_in.post("/workouts/1/edit", data=workout_data(minutes="0"))
    assert response.status_code == 400
    assert Workout.for_user(1)[0].minutes == 30


def test_delete_asks_for_confirmation_then_deletes(logged_in):
    logged_in.post("/workouts/new", data=workout_data())
    page = logged_in.get("/workouts/1/delete").get_data(as_text=True)
    assert "Delete this workout?" in page and len(Workout.for_user(1)) == 1
    logged_in.post("/workouts/1/delete")
    assert Workout.for_user(1) == []


def test_cannot_edit_or_delete_another_users_workout(client, auth):
    auth.register_and_login()
    client.post("/workouts/new", data=workout_data())
    client.post("/logout")
    auth.register_and_login(name="Other", email="other@example.com")
    for path in ("/workouts/1/edit", "/workouts/1/delete"):
        response = client.post(path, data=workout_data(), follow_redirects=True)
        assert "That workout was not found." in response.get_data(as_text=True)
    assert len(Workout.for_user(1)) == 1


def test_workout_pages_require_login(client):
    for path in ("/workouts", "/workouts/new", "/workouts/1/edit", "/workouts/1/delete"):
        response = client.get(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]
