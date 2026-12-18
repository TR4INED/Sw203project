"""RoutineExercise: one exercise inside a workout routine.

The record lives in routine_exercises.csv, but this class never touches the file: it
asks the repository for it.
"""


def _repositories():
    from repositories import current
    return current()


class RoutineExercise:
    def __init__(self, exercise_id, routine_id, name, sets=None, reps=None, minutes=None, position=1):
        self.exercise_id = exercise_id
        self.routine_id = routine_id
        self.name = name
        self.sets = sets
        self.reps = reps
        self.minutes = minutes
        self.position = position

    # -------------------------------------------------------------- queries
    @classmethod
    def create(cls, routine_id, name, sets=None, reps=None, minutes=None, position=1):
        return _repositories().routine_exercises.add(routine_id, name, sets, reps, minutes, position)

    @classmethod
    def for_routine(cls, routine_id):
        """The exercises of a routine, in the order the owner arranged them."""
        return _repositories().routine_exercises.for_routine(routine_id)

    @classmethod
    def delete_for_routine(cls, routine_id):
        return _repositories().routine_exercises.delete_for_routine(routine_id)

    @classmethod
    def replace_for_routine(cls, routine_id, exercises):
        """Replace the whole exercise list of a routine, keeping the given order (FR-17)."""
        return _repositories().routine_exercises.replace_for_routine(routine_id, exercises)

    # ------------------------------------------------------------ behaviour
    def delete(self):
        _repositories().routine_exercises.delete(self.exercise_id)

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
