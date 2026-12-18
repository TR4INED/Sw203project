"""WorkoutRepository: every read and write of workouts.csv."""
from models.workout import Workout

from .base import CsvRepository, to_float, to_int
from .csv_store import TableSpec


class WorkoutRepository(CsvRepository):
    table = TableSpec(
        "workouts.csv",
        ["workoutId", "userId", "activity", "date", "minutes", "intensity", "reps", "notes", "calories"],
        "workoutId",
    )

    # ------------------------------------------------------------- queries
    def get(self, workout_id):
        rows = self._find(workoutId=workout_id)
        return self._to_entity(rows[0]) if rows else None

    def get_for_user(self, workout_id, user_id):
        """The workout only if it exists and belongs to the user."""
        rows = self._find(workoutId=workout_id, userId=user_id)
        return self._to_entity(rows[0]) if rows else None

    def for_user(self, user_id):
        """All workouts of the user, newest first."""
        workouts = [self._to_entity(row) for row in self._find(userId=user_id)]
        return sorted(workouts, key=lambda workout: (workout.date, workout.workout_id), reverse=True)

    # -------------------------------------------------------------- writes
    def add(self, user_id, activity, date, minutes, intensity, reps=None, notes="", calories=None):
        row = {"userId": user_id, "activity": activity, "date": date, "minutes": minutes,
               "intensity": intensity, "reps": "" if reps is None else reps, "notes": notes,
               "calories": "" if calories is None else calories}
        return self.get(self._add(row))

    def save(self, workout):
        """Write the current values of a workout. False when the record is gone."""
        return self._update(workout.workout_id, self._to_row(workout))

    def delete(self, workout_id):
        return self._delete(workout_id)

    # ------------------------------------------------------------- mapping
    @staticmethod
    def _to_row(workout):
        return {
            "userId": workout.user_id, "activity": workout.activity, "date": workout.date,
            "minutes": workout.minutes, "intensity": workout.intensity,
            "reps": "" if workout.reps is None else workout.reps, "notes": workout.notes,
            "calories": "" if workout.calories is None else workout.calories,
        }

    @classmethod
    def _to_entity(cls, row):
        return Workout(
            workout_id=int(row["workoutId"]), user_id=int(row["userId"]),
            activity=row.get("activity", ""), date=row.get("date", ""),
            minutes=to_int(row.get("minutes")), intensity=row.get("intensity", ""),
            reps=to_int(row.get("reps")), notes=row.get("notes", ""),
            calories=to_float(row.get("calories")),
        )
