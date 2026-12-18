"""The password Adapter: the application's interface over hashlib.scrypt.

Four tests: a round trip through hash() then verify(), a wrong password, a stored value in
an unexpected format, and a seeded demo account from data/users.csv, which proves the
stored format is unchanged.
"""
import os

from repositories import build_registry
from services.passwords import ScryptPasswordHasher, hash_password, password_hasher, verify_password

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def test_a_hashed_password_verifies_and_keeps_the_stored_format():
    stored = hash_password("Passw0rd1")
    assert stored.startswith("scrypt:32768:8:1$")
    assert len(stored.split("$")) == 3
    assert verify_password("Passw0rd1", stored) is True
    assert isinstance(password_hasher, ScryptPasswordHasher)


def test_a_wrong_password_is_refused():
    stored = hash_password("Passw0rd1")
    assert verify_password("Passw0rd2", stored) is False
    assert verify_password("", stored) is False


def test_a_stored_value_in_an_unexpected_format_is_not_a_match():
    for stored in ("Passw0rd1", "scrypt:32768:8:1$only-two-parts", "scrypt:notanumber:8:1$salt$hash",
                   "pbkdf2:sha256:600000$salt$hash", "", None):
        assert password_hasher.verify("Passw0rd1", stored) is False


def test_a_seeded_demo_account_still_authenticates_from_users_csv():
    registry = build_registry(DATA_DIR)
    demo = registry.users.find_by_email("demo@example.com")
    assert demo is not None
    assert demo.verify_password("Demo1234") is True
    assert demo.verify_password("WrongPass1") is False
