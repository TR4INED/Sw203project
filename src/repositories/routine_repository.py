"""RoutineRepository: every read and write of routines.csv."""
from models.routine import Routine

from .base import CsvRepository, to_int
from .csv_store import TableSpec


class RoutineRepository(CsvRepository):
    table = TableSpec(
        "routines.csv",
        ["routineId", "userId", "title", "description", "isPublished", "publishedOn",
         "copiedFromRoutineId", "createdDate"],
        "routineId",
    )

    # ------------------------------------------------------------- queries
    def get(self, routine_id):
        rows = self._find(routineId=routine_id)
        return self._to_entity(rows[0]) if rows else None

    def get_for_user(self, routine_id, user_id):
        """The routine only if it exists and belongs to the user."""
        rows = self._find(routineId=routine_id, userId=user_id)
        return self._to_entity(rows[0]) if rows else None

    def for_user(self, user_id):
        """The user's own routines, newest first."""
        routines = [self._to_entity(row) for row in self._find(userId=user_id)]
        return sorted(routines, key=lambda routine: (routine.created_date, routine.routine_id),
                      reverse=True)

    def published(self, exclude_user_id=None, search=None, creator_id=None):
        """Every published routine, newest publication first (FR-19).

        `search` keeps the routines whose title contains the text, ignoring case, and
        `creator_id` keeps one user's routines; both are the shared-collection filter
        (FR-23). The two narrow the same collection, so they combine.
        """
        routines = [self._to_entity(row) for row in self._rows() if _is_published(row)]
        if exclude_user_id is not None:
            routines = [routine for routine in routines if routine.user_id != exclude_user_id]
        if creator_id is not None:
            routines = [routine for routine in routines if routine.user_id == creator_id]
        text = (search or "").strip().lower()
        if text:
            routines = [routine for routine in routines if text in (routine.title or "").lower()]
        return sorted(routines, key=lambda routine: (routine.published_on, routine.routine_id),
                      reverse=True)

    # -------------------------------------------------------------- writes
    def add(self, user_id, title, description="", created_date="", is_published=False,
            published_on="", copied_from_routine_id=None):
        row = {"userId": user_id, "title": title, "description": description,
               "isPublished": "yes" if is_published else "no", "publishedOn": published_on,
               "copiedFromRoutineId": "" if copied_from_routine_id is None else copied_from_routine_id,
               "createdDate": created_date}
        return self.get(self._add(row))

    def save(self, routine):
        return self._update(routine.routine_id, self._to_row(routine))

    def delete(self, routine_id):
        return self._delete(routine_id)

    # ------------------------------------------------------------- mapping
    @staticmethod
    def _to_row(routine):
        return {"userId": routine.user_id, "title": routine.title,
                "description": routine.description,
                "isPublished": "yes" if routine.is_published else "no",
                "publishedOn": routine.published_on,
                "copiedFromRoutineId": "" if routine.copied_from_routine_id is None
                else routine.copied_from_routine_id,
                "createdDate": routine.created_date}

    @classmethod
    def _to_entity(cls, row):
        copied = (row.get("copiedFromRoutineId") or "").strip()
        return Routine(
            to_int(row["routineId"]), to_int(row["userId"]), row.get("title", ""),
            row.get("description", ""), _is_published(row), row.get("publishedOn", ""),
            int(copied) if copied.isdigit() else None, row.get("createdDate", ""),
        )


def _is_published(row):
    return (row.get("isPublished") or "no").strip().lower() == "yes"
