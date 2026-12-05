"""Workout model: one logged workout (stored in workouts.csv)."""
from .csv_store import TableSpec, store


def _to_int(value):
    try:
        return int(float(value)) if value not in (None, "") else None
    except ValueError:
        return None


def _to_float(value):
    try:
        return float(value) if value not in (None, "") else None
    except ValueError:
        return None


class Workout:
    TABLE = TableSpec(
        "workouts.csv",
        ["workoutId", "userId", "activity", "date", "minutes", "intensity", "reps", "notes", "calories"],
        "workoutId",
    )
    INTENSITIES = ("low", "medium", "high")

    def __init__(self, workout_id, user_id, activity, date, minutes, intensity,
                 reps=None, notes="", calories=None):
        self.workout_id = workout_id
        self.user_id = user_id
        self.activity = activity
        self.date = date
        self.minutes = minutes
        self.intensity = intensity
        self.reps = reps
        self.notes = notes
        self.calories = calories

    @classmethod
    def from_row(cls, row):
        return cls(
            workout_id=int(row["workoutId"]), user_id=int(row["userId"]), activity=row.get("activity", ""),
            date=row.get("date", ""), minutes=_to_int(row.get("minutes")),
            intensity=row.get("intensity", ""), reps=_to_int(row.get("reps")),
            notes=row.get("notes", ""), calories=_to_float(row.get("calories")),
        )

    def to_row(self):
        return {
            "userId": self.user_id, "activity": self.activity, "date": self.date,
            "minutes": self.minutes, "intensity": self.intensity,
            "reps": "" if self.reps is None else self.reps, "notes": self.notes,
            "calories": "" if self.calories is None else self.calories,
        }

    @classmethod
    def create(cls, user_id, activity, date, minutes, intensity, reps=None, notes="", calories=None):
        workout = cls(None, user_id, activity, date, minutes, intensity, reps, notes, calories)
        workout.workout_id = store.append(cls.TABLE, workout.to_row())
        return workout

    @classmethod
    def get_for_user(cls, workout_id, user_id):
        """Return the workout only if it exists and belongs to the user."""
        rows = store.find(cls.TABLE, workoutId=workout_id, userId=user_id)
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def for_user(cls, user_id):
        """All workouts of the user, newest first."""
        workouts = [cls.from_row(row) for row in store.find(cls.TABLE, userId=user_id)]
        return sorted(workouts, key=lambda w: (w.date, w.workout_id), reverse=True)

    def save(self):
        if not store.update(self.TABLE, self.workout_id, self.to_row()):
            raise OSError("The workout no longer exists.")

    def delete(self):
        store.delete(self.TABLE, self.workout_id)
