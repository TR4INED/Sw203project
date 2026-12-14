"""RoutineExercise model: one exercise inside a workout routine (stored in routine_exercises.csv)."""
from .csv_store import TableSpec, store


def _to_int(value):
    try:
        return int(float(value)) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


class RoutineExercise:
    TABLE = TableSpec(
        "routine_exercises.csv",
        ["exerciseId", "routineId", "name", "sets", "reps", "minutes", "position"],
        "exerciseId",
    )

    def __init__(self, exercise_id, routine_id, name, sets=None, reps=None, minutes=None, position=1):
        self.exercise_id = exercise_id
        self.routine_id = routine_id
        self.name = name
        self.sets = sets
        self.reps = reps
        self.minutes = minutes
        self.position = position

    @classmethod
    def from_row(cls, row):
        return cls(int(row["exerciseId"]), int(row["routineId"]), row.get("name", ""),
                   _to_int(row.get("sets")), _to_int(row.get("reps")), _to_int(row.get("minutes")),
                   _to_int(row.get("position")) or 1)

    def to_row(self):
        return {"routineId": self.routine_id, "name": self.name,
                "sets": "" if self.sets is None else self.sets,
                "reps": "" if self.reps is None else self.reps,
                "minutes": "" if self.minutes is None else self.minutes,
                "position": self.position}

    @classmethod
    def create(cls, routine_id, name, sets=None, reps=None, minutes=None, position=1):
        exercise_id = store.append(cls.TABLE, {
            "routineId": routine_id, "name": name,
            "sets": "" if sets is None else sets, "reps": "" if reps is None else reps,
            "minutes": "" if minutes is None else minutes, "position": position})
        return cls(exercise_id, routine_id, name, sets, reps, minutes, position)

    @classmethod
    def for_routine(cls, routine_id):
        """The exercises of a routine, in the order the owner arranged them."""
        exercises = [cls.from_row(row) for row in store.find(cls.TABLE, routineId=routine_id)]
        return sorted(exercises, key=lambda e: (e.position, e.exercise_id))

    @classmethod
    def delete_for_routine(cls, routine_id):
        return store.delete_where(cls.TABLE, "routineId", routine_id)

    @classmethod
    def replace_for_routine(cls, routine_id, exercises):
        """Replace the whole exercise list of a routine, keeping the given order (FR-17)."""
        cls.delete_for_routine(routine_id)
        created = []
        for position, exercise in enumerate(exercises, start=1):
            created.append(cls.create(routine_id, exercise["name"], exercise.get("sets"),
                                      exercise.get("reps"), exercise.get("minutes"), position))
        return created

    def delete(self):
        store.delete(self.TABLE, self.exercise_id)

    def details_text(self):
        """The prescription in words, for example '3 sets x 12 reps' or '20 minutes'."""
        parts = []
        if self.sets is not None:
            parts.append(f"{self.sets} sets")
        if self.reps is not None:
            parts.append(f"{self.reps} reps")
        if self.minutes is not None:
            parts.append(f"{self.minutes} minute" + ("" if self.minutes == 1 else "s"))
        return " x ".join(parts) if len(parts) <= 2 else ", ".join(parts)
