"""Routine model: one workout routine and its publication state (stored in routines.csv)."""
from datetime import date

from .csv_store import TableSpec, store
from .routine_exercise import RoutineExercise


class Routine:
    TABLE = TableSpec(
        "routines.csv",
        ["routineId", "userId", "title", "description", "isPublished", "publishedOn",
         "copiedFromRoutineId", "createdDate"],
        "routineId",
    )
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
        """Save a routine and its exercises. Without exercises it is saved empty (validation is the caller's job)."""
        routine_id = store.append(cls.TABLE, {
            "userId": user_id, "title": title, "description": description,
            "isPublished": "no", "publishedOn": "", "copiedFromRoutineId": "",
            "createdDate": date.today().isoformat()})
        if exercises:
            RoutineExercise.replace_for_routine(routine_id, exercises)
        return cls.get(routine_id)

    @classmethod
    def from_row(cls, row):
        copied = (row.get("copiedFromRoutineId") or "").strip()
        return cls(int(row["routineId"]), int(row["userId"]), row.get("title", ""),
                   row.get("description", ""), (row.get("isPublished") or "no").strip().lower() == "yes",
                   row.get("publishedOn", ""), int(copied) if copied.isdigit() else None,
                   row.get("createdDate", ""))

    # ------------------------------------------------------------- reading
    @classmethod
    def get(cls, routine_id):
        rows = store.find(cls.TABLE, routineId=routine_id)
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def get_for_user(cls, routine_id, user_id):
        """Return the routine only if it exists and belongs to the user."""
        rows = store.find(cls.TABLE, routineId=routine_id, userId=user_id)
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def for_user(cls, user_id):
        """The user's own routines, newest first."""
        routines = [cls.from_row(row) for row in store.find(cls.TABLE, userId=user_id)]
        return sorted(routines, key=lambda r: (r.created_date, r.routine_id), reverse=True)

    @classmethod
    def published(cls, exclude_user_id=None):
        """Every published routine, newest publication first (FR-19)."""
        routines = [cls.from_row(row) for row in store.read_all(cls.TABLE)]
        routines = [r for r in routines if r.is_published]
        if exclude_user_id is not None:
            routines = [r for r in routines if r.user_id != exclude_user_id]
        return sorted(routines, key=lambda r: (r.published_on, r.routine_id), reverse=True)

    @classmethod
    def published_by_others(cls, user_id):
        return cls.published(exclude_user_id=user_id)

    def exercises(self):
        return RoutineExercise.for_routine(self.routine_id)

    def exercise_count(self):
        return len(self.exercises())

    def owner_copy_exists(self, user_id):
        """True when this user already saved a copy of this routine (FR-20 duplicate policy)."""
        for routine in self.for_user(user_id):
            if routine.copied_from_routine_id == self.routine_id:
                return True
        return False

    # ------------------------------------------------------------ updating
    def to_row(self):
        return {"userId": self.user_id, "title": self.title, "description": self.description,
                "isPublished": "yes" if self.is_published else "no",
                "publishedOn": self.published_on,
                "copiedFromRoutineId": "" if self.copied_from_routine_id is None else self.copied_from_routine_id,
                "createdDate": self.created_date}

    def save(self):
        if not store.update(self.TABLE, self.routine_id, self.to_row()):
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
        RoutineExercise.delete_for_routine(self.routine_id)
        store.delete(self.TABLE, self.routine_id)

    def copy_for(self, user_id):
        """Save an independent copy of this routine under another user (FR-20)."""
        copied = Routine.create(user_id, self.title, self.description,
                                [{"name": e.name, "sets": e.sets, "reps": e.reps, "minutes": e.minutes}
                                 for e in self.exercises()])
        copied.copied_from_routine_id = self.routine_id
        copied.save()
        return copied
