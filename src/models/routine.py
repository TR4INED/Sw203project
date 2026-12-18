"""Routine: one workout routine and its publication state.

The records live in routines.csv and routine_exercises.csv, but this class never touches
the files: it asks the repositories for them.
"""
from datetime import date


def _repositories():
    from repositories import current
    return current()


class Routine:
    TITLE_MAX = 80
    DESCRIPTION_MAX = 500

    def __init__(self, routine_id, user_id, title, description="", is_published=False,
                 published_on="", copied_from_routine_id=None, created_date=""):
        self.routine_id = routine_id
        self.user_id = user_id
        self.title = title
        self.description = description
        self.is_published = bool(is_published)
        self.published_on = published_on
        self.copied_from_routine_id = copied_from_routine_id
        self.created_date = created_date

    # ------------------------------------------------------------ creation
    @classmethod
    def create(cls, user_id, title, description="", exercises=None):
        """Save a routine and its exercises. Without exercises it is saved empty (validation is the caller's job).

        If the exercises cannot be saved, the routine is removed again, so a failed save
        never leaves a routine without its exercises behind.
        """
        routine = _repositories().routines.add(user_id, title, description,
                                               created_date=date.today().isoformat())
        if exercises:
            try:
                _repositories().routine_exercises.replace_for_routine(routine.routine_id, exercises)
            except OSError:
                _repositories().routines.delete(routine.routine_id)
                raise
        return routine

    # ------------------------------------------------------------- reading
    @classmethod
    def get(cls, routine_id):
        return _repositories().routines.get(routine_id)

    @classmethod
    def get_for_user(cls, routine_id, user_id):
        """Return the routine only if it exists and belongs to the user."""
        return _repositories().routines.get_for_user(routine_id, user_id)

    @classmethod
    def for_user(cls, user_id):
        """The user's own routines, newest first."""
        return _repositories().routines.for_user(user_id)

    @classmethod
    def published(cls, exclude_user_id=None, search=None, creator_id=None):
        """Every published routine, newest publication first (FR-19)."""
        return _repositories().routines.published(exclude_user_id, search, creator_id)

    @classmethod
    def published_by_others(cls, user_id, search=None, creator_id=None):
        """Published routines of other users, optionally narrowed by title and creator (FR-23)."""
        return cls.published(exclude_user_id=user_id, search=search, creator_id=creator_id)

    def exercises(self):
        return _repositories().routine_exercises.for_routine(self.routine_id)

    def exercise_count(self):
        return len(self.exercises())

    def owner_copy_exists(self, user_id):
        """True when this user already saved a copy of this routine (FR-20 duplicate policy)."""
        for routine in self.for_user(user_id):
            if routine.copied_from_routine_id == self.routine_id:
                return True
        return False

    # ------------------------------------------------------------ updating
    def save(self):
        if not _repositories().routines.save(self):
            raise OSError("The routine no longer exists.")

    def is_publishable(self):
        """Publication requirements (FR-18): a title and at least one exercise with a name."""
        return bool((self.title or "").strip()) and all(e.name.strip() for e in self.exercises()) \
            and self.exercise_count() > 0

    def set_published(self, published):
        if published and not self.is_publishable():
            raise ValueError("The routine does not meet the publication requirements.")
        self.is_published = bool(published)
        self.published_on = date.today().isoformat() if published else ""
        self.save()

    def delete(self):
        _repositories().routine_exercises.delete_for_routine(self.routine_id)
        _repositories().routines.delete(self.routine_id)

    def copy_for(self, user_id):
        """Save an independent copy of this routine under another user (FR-20)."""
        copied = Routine.create(user_id, self.title, self.description,
                                [{"name": e.name, "sets": e.sets, "reps": e.reps, "minutes": e.minutes}
                                 for e in self.exercises()])
        copied.copied_from_routine_id = self.routine_id
        copied.save()
        return copied
