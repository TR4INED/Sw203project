"""Integration: every auth route, driven through the test client."""
from models.user import User


# --------------------------------------------------------------- route tests
def test_route_auth_home(client):
    response = client.get("/")
    assert response.status_code == 302 and "/login" in response.headers["Location"]


def test_route_auth_register(flow):
    flow.get("/register", expect="Create an account")
    flow.post("/register", {"name": "New User", "email": "new@example.com", "password": "Passw0rd1",
                            "confirm_password": "Passw0rd1", "accept_disclaimer": "1"},
              expect="Account created. You can now log in.")
    assert User.find_by_email("new@example.com") is not None


def test_route_auth_login(flow, auth):
    auth.register()
    flow.get("/login", expect="Log in")
    flow.post("/login", {"email": "test@example.com", "password": "Passw0rd1"})
    flow.get("/dashboard", expect="Welcome, Test User")


def test_route_auth_logout(member, flow):
    flow.post("/logout", expect="You have been logged out.")
    response = member.get("/dashboard")
    assert response.status_code == 302 and "/login" in response.headers["Location"]


def test_route_auth_dashboard(member, flow):
    flow.get("/dashboard", expect="Welcome, Test User")


def test_route_auth_profile(member, flow):
    flow.get("/profile", expect="test@example.com")
    flow.post("/profile", dict(PROFILE_DATA), expect="Profile updated.")
    assert User.find_by_email("test@example.com").height_cm == 175.0


PROFILE_DATA = {"name": "Test User", "birth_date": "2000-05-14", "sex": "male",
                "height_cm": "175", "weight_kg": "70", "activity_level": "moderate"}


# ---------------------------------------------------------------- main flow
def test_a_new_account_can_register_log_in_and_fill_its_profile(flow, auth):
    auth.register()
    flow.post("/login", {"email": "test@example.com", "password": "Passw0rd1"})
    flow.post("/profile", PROFILE_DATA, expect="Profile updated.")
    user = User.find_by_email("test@example.com")
    assert (user.name, user.sex, user.height_cm, user.weight_kg, user.activity_level) == \
        ("Test User", "male", 175.0, 70.0, "moderate")


def test_the_home_page_sends_a_logged_in_user_to_the_dashboard(member):
    response = member.get("/")
    assert response.status_code == 302 and "/dashboard" in response.headers["Location"]


def test_login_returns_the_user_to_the_page_they_asked_for(flow, auth):
    auth.register()
    response = flow.client.post("/login", data={"email": "test@example.com",
                                               "password": "Passw0rd1", "next": "/goals"})
    assert response.status_code == 302 and response.headers["Location"] == "/goals"


# ---------------------------------------------------------- alternate flows
def test_registration_rejects_a_bad_form_and_keeps_nothing(flow):
    flow.post("/register", {"name": "", "email": "not-an-email", "password": "short"},
              status=400, expect="Name is required.")
    assert User.find_by_email("not-an-email") is None


def test_registration_rejects_an_email_that_is_already_used(flow, auth):
    auth.register()
    flow.post("/register", {"name": "Someone", "email": "test@example.com", "password": "Passw0rd1",
                            "confirm_password": "Passw0rd1", "accept_disclaimer": "1"},
              status=400, expect="This email address is already registered.")


def test_login_rejects_a_wrong_password(flow, auth):
    auth.register()
    flow.post("/login", {"email": "test@example.com", "password": "WrongPass1"},
              status=401, expect="Incorrect email address or password.")


def test_login_rejects_an_empty_form(flow):
    flow.post("/login", {"email": "", "password": ""}, status=400,
              expect="Please enter your email address and password.")


def test_the_profile_rejects_invalid_values_and_keeps_the_old_ones(member, flow):
    flow.post("/profile", {"name": "", "height_cm": "10", "weight_kg": "abc"},
              status=400, expect="Height (cm) must be at least 50")
    user = User.find_by_email("test@example.com")
    assert (user.name, user.height_cm) == ("Test User", 175.0)


def test_a_profile_save_failure_keeps_the_previous_profile(member, flow, broken):
    broken(User, "update_profile")
    flow.post("/profile", {"name": "Other", "weight_kg": "80"}, status=500,
              expect="The profile could not be saved.")
    assert User.find_by_email("test@example.com").name == "Test User"


def test_a_registration_write_failure_is_reported(flow, broken):
    broken(User, "create")
    flow.post("/register", {"name": "New User", "email": "new@example.com", "password": "Passw0rd1",
                            "confirm_password": "Passw0rd1", "accept_disclaimer": "1"},
              status=500, expect="The account could not be created.")


def test_every_protected_page_sends_an_anonymous_visitor_to_the_login_page(client):
    for path in ("/dashboard", "/profile", "/workouts", "/meals", "/goals", "/progress",
                 "/routines", "/shared", "/summary", "/measurements", "/calculators", "/export"):
        response = client.get(path)
        assert response.status_code == 302, path
        assert "/login" in response.headers["Location"], path
