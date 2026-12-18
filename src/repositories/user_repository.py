"""UserRepository: every read and write of users.csv."""
from models.user import User

from .base import CsvRepository, to_float, to_int
from .csv_store import TableSpec


class UserRepository(CsvRepository):
    table = TableSpec(
        "users.csv",
        ["userId", "name", "email", "passwordHash", "birthDate", "sex", "heightCm",
         "weightKg", "activityLevel", "calorieTarget", "units"],
        "userId",
    )

    # Profile attribute name -> CSV column. Callers use the attribute names only.
    COLUMNS = {
        "name": "name", "birth_date": "birthDate", "sex": "sex", "height_cm": "heightCm",
        "weight_kg": "weightKg", "activity_level": "activityLevel",
        "calorie_target": "calorieTarget", "units": "units",
    }

    # ------------------------------------------------------------- queries
    def get(self, user_id):
        rows = self._find(userId=user_id)
        return self._to_entity(rows[0]) if rows else None

    def find_by_email(self, email):
        email = (email or "").strip().lower()
        for row in self._rows():
            if (row.get("email") or "").strip().lower() == email:
                return self._to_entity(row)
        return None

    def email_exists(self, email):
        return self.find_by_email(email) is not None

    # -------------------------------------------------------------- writes
    def add(self, name, email, password_hash, units="metric"):
        """Store a new account and return it."""
        row = {"name": name, "email": email, "passwordHash": password_hash, "units": units}
        return self.get(self._add(row))

    def update(self, user_id, **fields):
        """Save profile fields, given by attribute name.

        Returns the fields that were applied, or None when the record is gone.
        """
        applied = {key: value for key, value in fields.items() if key in self.COLUMNS}
        changes = {self.COLUMNS[key]: value for key, value in applied.items()}
        return applied if self._update(user_id, changes) else None

    # ------------------------------------------------------------- mapping
    @staticmethod
    def _to_entity(row):
        return User(
            user_id=int(row["userId"]), name=row.get("name", ""), email=row.get("email", ""),
            password_hash=row.get("passwordHash", ""), birth_date=row.get("birthDate", ""),
            sex=row.get("sex", ""), height_cm=to_float(row.get("heightCm")),
            weight_kg=to_float(row.get("weightKg")), activity_level=row.get("activityLevel", ""),
            calorie_target=to_int(row.get("calorieTarget")), units=row.get("units") or "metric",
        )
