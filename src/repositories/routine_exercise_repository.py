"""RoutineExerciseRepository: every read and write of routine_exercises.csv."""
from models.routine_exercise import RoutineExercise

from .base import CsvRepository, to_int
from .csv_store import TableSpec


class RoutineExerciseRepository(CsvRepository):
    table = TableSpec(
        "routine_exercises.csv",
        ["exerciseId", "routineId", "name", "sets", "reps", "minutes", "position"],
        "exerciseId",
    )

    # ------------------------------------------------------------- queries
    def get(self, exercise_id):
        rows = self._find(exerciseId=exercise_id)
        return self._to_entity(rows[0]) if rows else None

    def for_routine(self, routine_id):
        """The exercises of a routine, in the order the owner arranged them."""
        exercises = [self._to_entity(row) for row in self._find(routineId=routine_id)]
        return sorted(exercises, key=lambda exercise: (exercise.position, exercise.exercise_id))

    # -------------------------------------------------------------- writes
    def add(self, routine_id, name, sets=None, reps=None, minutes=None, position=1):
        row = {"routineId": routine_id, "name": name,
               "sets": "" if sets is None else sets, "reps": "" if reps is None else reps,
               "minutes": "" if minutes is None else minutes, "position": position}
        return self.get(self._add(row))

    def delete(self, exercise_id):
        return self._delete(exercise_id)

    def delete_for_routine(self, routine_id):
        """Remove every exercise of a routine. Returns how many were removed."""
        return self._delete_where("routineId", routine_id)

    def replace_for_routine(self, routine_id, exercises):
        """Replace the whole exercise list of a routine, keeping the given order (FR-17)."""
        self.delete_for_routine(routine_id)
        return [self.add(routine_id, exercise["name"], exercise.get("sets"),
                         exercise.get("reps"), exercise.get("minutes"), position)
                for position, exercise in enumerate(exercises, start=1)]

    # ------------------------------------------------------------- mapping
    @staticmethod
    def _to_entity(row):
        return RoutineExercise(
            to_int(row["exerciseId"]), to_int(row["routineId"]), row.get("name", ""),
            to_int(row.get("sets")), to_int(row.get("reps")), to_int(row.get("minutes")),
            to_int(row.get("position")) or 1,
        )
