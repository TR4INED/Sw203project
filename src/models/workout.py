"""Workout: one logged workout.

The record lives in workouts.csv, but this class never touches the file: it asks the
repository for it (see repositories/workout_repository.py).
"""


def _repositories():
    from repositories import current
    return current()


class Workout:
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

    # -------------------------------------------------------------- queries
    @classmethod
    def create(cls, user_id, activity, date, minutes, intensity, reps=None, notes="", calories=None):
        return _repositories().workouts.add(
            user_id, activity, date, minutes, intensity, reps, notes, calories)

    @classmethod
    def get_for_user(cls, workout_id, user_id):
        """Return the workout only if it exists and belongs to the user."""
        return _repositories().workouts.get_for_user(workout_id, user_id)

    @classmethod
    def for_user(cls, user_id):
        """All workouts of the user, newest first."""
        return _repositories().workouts.for_user(user_id)

    # ------------------------------------------------------------ behaviour
    def save(self):
        if not _repositories().workouts.save(self):
            raise OSError("The workout no longer exists.")

    def delete(self):
        _repositories().workouts.delete(self.workout_id)
