from models.user import User


def test_register_success_stores_hashed_password(auth, client):
    response = auth.register()
    assert response.status_code == 302 and response.headers["Location"].endswith("/login")
    user = User.find_by_email("test@example.com")
    assert user is not None and user.name == "Test User"
    assert user.password_hash != "Passw0rd1" and user.verify_password("Passw0rd1")


def test_register_missing_fields_lists_each_problem(client):
    response = client.post("/register", data={})
    assert response.status_code == 400
    page = response.get_data(as_text=True)
    assert "Name is required." in page and "Email address is required." in page
    assert "Password is required." in page and "accept the health disclaimer" in page


def test_register_rejects_duplicate_email(auth):
    auth.register()
    response = auth.register(name="Other")
    assert response.status_code == 400
    assert "already registered" in response.get_data(as_text=True)


def test_register_rejects_bad_email_and_weak_password(auth):
    assert "valid email" in auth.register(email="not-an-email").get_data(as_text=True)
    assert "at least 8 characters" in auth.register(email="a@b.com", password="short").get_data(as_text=True)
    assert "at least 8 characters" in auth.register(email="a@b.com", password="onlyletters").get_data(as_text=True)


def test_register_rejects_password_mismatch(client):
    response = client.post("/register", data={
        "name": "A", "email": "a@b.com", "password": "Passw0rd1",
        "confirm_password": "Different1", "accept_disclaimer": "1"})
    assert response.status_code == 400 and "do not match" in response.get_data(as_text=True)


def test_login_success_and_dashboard(auth, client):
    auth.register()
    response = auth.login()
    assert response.status_code == 302 and response.headers["Location"].endswith("/dashboard")
    assert "Welcome, Test User" in client.get("/dashboard").get_data(as_text=True)


def test_login_wrong_password_gives_generic_error(auth):
    auth.register()
    response = auth.login(password="Wrong1234")
    assert response.status_code == 401
    assert "Incorrect email address or password." in response.get_data(as_text=True)
    unknown = auth.login(email="nobody@example.com")
    assert "Incorrect email address or password." in unknown.get_data(as_text=True)


def test_login_empty_fields_are_requested(client):
    response = client.post("/login", data={"email": "", "password": ""})
    assert response.status_code == 400
    assert "enter your email address and password" in response.get_data(as_text=True)


def test_logout_ends_session(auth, client):
    auth.register_and_login()
    client.post("/logout")
    response = client.get("/dashboard")
    assert response.status_code == 302 and "/login" in response.headers["Location"]


def test_protected_pages_redirect_to_login(client):
    for path in ("/dashboard", "/profile"):
        response = client.get(path)
        assert response.status_code == 302 and "/login" in response.headers["Location"]


def test_profile_view_and_update(logged_in):
    page = logged_in.get("/profile").get_data(as_text=True)
    assert "test@example.com" in page
    response = logged_in.post("/profile", data={
        "name": "New Name", "birth_date": "2000-01-31", "sex": "female", "height_cm": "170",
        "weight_kg": "65.5", "activity_level": "moderate"})
    assert response.status_code == 302
    user = User.find_by_email("test@example.com")
    assert (user.name, user.sex, user.height_cm, user.weight_kg, user.activity_level) == \
        ("New Name", "female", 170.0, 65.5, "moderate")
    assert user.age is not None


def test_profile_rejects_invalid_values_and_keeps_old_data(logged_in):
    response = logged_in.post("/profile", data={"name": "", "height_cm": "10", "weight_kg": "abc"})
    assert response.status_code == 400
    page = response.get_data(as_text=True)
    assert "Name is required." in page and "Height (cm) must be at least 50" in page
    assert "Weight (kg) must be a number." in page
    assert User.find_by_email("test@example.com").name == "Test User"
