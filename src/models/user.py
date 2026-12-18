"""User: one registered user and their profile.

The record lives in users.csv, but this class never touches the file: it asks the
repository for it (see repositories/user_repository.py).
"""
from datetime import date

from services.passwords import password_hasher


def _repositories():
    # Imported here, not at the top: the repositories build the entities, so a
    # module-level import would be circular.
    from repositories import current
    return current()


class User:
    SEXES = ("male", "female")
    ACTIVITY_LEVELS = ("sedentary", "light", "moderate", "active", "very active")

    def __init__(self, user_id, name, email, password_hash, birth_date="", sex="",
                 height_cm=None, weight_kg=None, activity_level="", calorie_target=None,
                 units="metric"):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.birth_date = birth_date
        self.sex = sex
        self.height_cm = height_cm
        self.weight_kg = weight_kg
        self.activity_level = activity_level
        self.calorie_target = calorie_target
        self.units = units

    # -------------------------------------------------------------- queries
    @classmethod
    def get(cls, user_id):
        return _repositories().users.get(user_id)

    @classmethod
    def find_by_email(cls, email):
        return _repositories().users.find_by_email(email)

    @classmethod
    def email_exists(cls, email):
        return _repositories().users.email_exists(email)

    @classmethod
    def create(cls, name, email, password):
        """Create an account. The password is stored hashed, never as plain text."""
        return _repositories().users.add(
            name, email.strip().lower(), password_hasher.hash(password))

    # ------------------------------------------------------------ behaviour
    def verify_password(self, password):
        """True when the password matches the stored hash (see services/passwords.py)."""
        return password_hasher.verify(password, self.password_hash)

    def update_profile(self, **fields):
        """Save profile fields (name, birth_date, sex, height_cm, weight_kg, activity_level)."""
        applied = _repositories().users.update(self.user_id, **fields)
        if applied is None:
            raise OSError("The user record no longer exists.")
        for key, value in applied.items():
            setattr(self, key, value)

    @property
    def age(self):
        try:
            born = date.fromisoformat(self.birth_date)
        except (TypeError, ValueError):
            return None
        today = date.today()
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))
