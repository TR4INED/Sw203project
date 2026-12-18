"""GoalRepository: every read and write of goals.csv."""
from models.goal import Goal

from .base import CsvRepository, to_float, to_int
from .csv_store import TableSpec


class GoalRepository(CsvRepository):
    table = TableSpec(
        "goals.csv",
        ["goalId", "userId", "goalType", "targetValue", "startDate", "targetDate", "status"],
        "goalId",
    )

    # ------------------------------------------------------------- queries
    def get(self, goal_id):
        rows = self._find(goalId=goal_id)
        return self._to_entity(rows[0]) if rows else None

    def get_for_user(self, goal_id, user_id):
        """The goal only if it exists and belongs to the user (FR-13)."""
        rows = self._find(goalId=goal_id, userId=user_id)
        return self._to_entity(rows[0]) if rows else None

    def for_user(self, user_id):
        """All goals of the user: active first, then the oldest start date."""
        goals = [self._to_entity(row) for row in self._find(userId=user_id)]
        return sorted(goals, key=lambda goal: (goal.status != "active", goal.start_date, goal.goal_id))

    def active_for_user(self, user_id):
        return [goal for goal in self.for_user(user_id) if goal.status == "active"]

    # -------------------------------------------------------------- writes
    def add(self, user_id, goal_type, target_value, start_date, target_date, status="active"):
        row = {"userId": user_id, "goalType": goal_type, "targetValue": target_value,
               "startDate": start_date, "targetDate": target_date, "status": status}
        return self.get(self._add(row))

    def save(self, goal):
        return self._update(goal.goal_id, self._to_row(goal))

    def delete(self, goal_id):
        return self._delete(goal_id)

    # ------------------------------------------------------------- mapping
    @staticmethod
    def _to_row(goal):
        return {"userId": goal.user_id, "goalType": goal.goal_type,
                "targetValue": goal.target_value, "startDate": goal.start_date,
                "targetDate": goal.target_date, "status": goal.status}

    @classmethod
    def _to_entity(cls, row):
        return Goal(to_int(row["goalId"]), to_int(row["userId"]), row.get("goalType", ""),
                    to_float(row.get("targetValue")), row.get("startDate", ""),
                    row.get("targetDate", ""), row.get("status") or "active")
