"""User model: one registered user and their profile (stored in users.csv)."""
from datetime import date

from werkzeug.security import check_password_hash, generate_password_hash

from .csv_store import TableSpec, store


def _to_float(value):
    try:
        return float(value) if value not in (None, "") else None
    except ValueError:
        return None


def _to_int(value):
    number = _to_float(value)
    return int(number) if number is not None else None


class User:
    TABLE = TableSpec(
        "users.csv",
        ["userId", "name", "email", "passwordHash", "birthDate", "sex", "heightCm",
         "weightKg", "activityLevel", "calorieTarget", "units"],
        "userId",
    )
    SEXES = ("male", "female")
    ACTIVITY_LEVELS = ("sedentary", "light", "moderate", "active", "very active")

    # Python attribute name -> CSV column name
    _COLUMNS = {
        "name": "name", "birth_date": "birthDate", "sex": "sex", "height_cm": "heightCm",
        "weight_kg": "weightKg", "activity_level": "activityLevel",
        "calorie_target": "calorieTarget", "units": "units",
    }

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

    @classmethod
    def from_row(cls, row):
        return cls(
            user_id=int(row["userId"]), name=row.get("name", ""), email=row.get("email", ""),
            password_hash=row.get("passwordHash", ""), birth_date=row.get("birthDate", ""),
            sex=row.get("sex", ""), height_cm=_to_float(row.get("heightCm")),
            weight_kg=_to_float(row.get("weightKg")), activity_level=row.get("activityLevel", ""),
            calorie_target=_to_int(row.get("calorieTarget")), units=row.get("units") or "metric",
        )

    @classmethod
    def get(cls, user_id):
        rows = store.find(cls.TABLE, userId=user_id)
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def find_by_email(cls, email):
        email = (email or "").strip().lower()
        for row in store.read_all(cls.TABLE):
            if (row.get("email") or "").strip().lower() == email:
                return cls.from_row(row)
        return None

    @classmethod
    def email_exists(cls, email):
        return cls.find_by_email(email) is not None

    @classmethod
    def create(cls, name, email, password):
        """Create an account. The password is stored hashed, never as plain text."""
        row = {
            "name": name, "email": email.strip().lower(),
            "passwordHash": generate_password_hash(password), "units": "metric",
        }
        return cls.get(store.append(cls.TABLE, row))

    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)

    def update_profile(self, **fields):
        """Save profile fields (name, birth_date, sex, height_cm, weight_kg, activity_level)."""
        changes = {self._COLUMNS[key]: value for key, value in fields.items() if key in self._COLUMNS}
        if not store.update(self.TABLE, self.user_id, changes):
            raise OSError("The user record no longer exists.")
        for key, value in fields.items():
            if key in self._COLUMNS:
                setattr(self, key, value)

    @property
    def age(self):
        try:
            born = date.fromisoformat(self.birth_date)
        except (TypeError, ValueError):
            return None
        today = date.today()
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))
