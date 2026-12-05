"""Shared test fixtures. Every test gets a fresh app with its own empty data folder."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "src"))

from app import create_app  # noqa: E402


@pytest.fixture()
def app(tmp_path):
    return create_app({"TESTING": True, "SECRET_KEY": "test-key", "DATA_DIR": str(tmp_path)})


@pytest.fixture()
def client(app):
    return app.test_client()


class AuthHelper:
    """Small helper for registering and logging in during tests."""

    def __init__(self, client):
        self.client = client

    def register(self, name="Test User", email="test@example.com", password="Passw0rd1"):
        return self.client.post("/register", data={
            "name": name, "email": email, "password": password,
            "confirm_password": password, "accept_disclaimer": "1"})

    def login(self, email="test@example.com", password="Passw0rd1"):
        return self.client.post("/login", data={"email": email, "password": password})

    def register_and_login(self, **kwargs):
        self.register(**kwargs)
        return self.login(kwargs.get("email", "test@example.com"), kwargs.get("password", "Passw0rd1"))

    def set_weight(self, weight="70"):
        return self.client.post("/profile", data={"name": "Test User", "weight_kg": weight})


@pytest.fixture()
def auth(client):
    return AuthHelper(client)


@pytest.fixture()
def logged_in(client, auth):
    """A client that is already registered and logged in (no weight in the profile yet)."""
    auth.register_and_login()
    return client
