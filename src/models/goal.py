"""Goal model: one fitness goal and the progress made toward it (stored in goals.csv)."""
from datetime import date, timedelta

from .csv_store import TableSpec, store
from .meal import Meal
from .workout import Workout


def _to_float(value):
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


class Goal:
    TABLE = TableSpec(
        "goals.csv",
        ["goalId", "userId", "goalType", "targetValue", "startDate", "targetDate", "status"],
        "goalId",
    )
    # Every supported measurement, with the range a target value may take (FR-12).
    TYPES = {
        "workout_count": {"label": "Workouts per week", "unit": "workouts/week", "direction": "at_least",
                          "minimum": 1, "maximum": 21, "hint": "How many workouts you want to do each week."},
        "workout_minutes": {"label": "Workout minutes per week", "unit": "minutes/week", "direction": "at_least",
                            "minimum": 10, "maximum": 3000, "hint": "How many minutes of exercise you want each week."},
        "calories_burned": {"label": "Calories burned per week", "unit": "kcal/week", "direction": "at_least",
                            "minimum": 50, "maximum": 20000, "hint": "Estimated calories to burn each week."},
        "calorie_intake": {"label": "Average daily calorie intake", "unit": "kcal/day", "direction": "at_most",
                           "minimum": 500, "maximum": 10000, "hint": "The average daily intake you want to stay under."},
    }
    STATUSES = ("active", "completed", "discontinued")
    DEFAULT_DAYS = 28  # a goal created without a target date covers the next four weeks

    def __init__(self, goal_id, user_id, goal_type, target_value, start_date, target_date, status="active"):
        self.goal_id = goal_id
        self.user_id = user_id
        self.goal_type = goal_type
        self.target_value = target_value
        self.start_date = start_date
        self.target_date = target_date
        self.status = status

    # ------------------------------------------------------------ creation
    @classmethod
    def create(cls, user_id, goal_type, target_value, start_date, target_date):
        row = {"userId": user_id, "goalType": goal_type, "targetValue": target_value,
               "startDate": start_date, "targetDate": target_date, "status": "active"}
        goal_id = store.append(cls.TABLE, row)
        return cls(goal_id, user_id, goal_type, target_value, start_date, target_date, "active")

    @classmethod
    def default_target_date(cls, start):
        """The target date used when the user does not give one."""
        return (start + timedelta(days=cls.DEFAULT_DAYS)).isoformat()

    # -------------------------------------------------------------- reading
    @classmethod
    def from_row(cls, row):
        return cls(int(row["goalId"]), int(row["userId"]), row.get("goalType", ""),
                   _to_float(row.get("targetValue")), row.get("startDate", ""),
                   row.get("targetDate", ""), row.get("status") or "active")

    @classmethod
    def get(cls, goal_id):
        rows = store.find(cls.TABLE, goalId=goal_id)
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def get_for_user(cls, goal_id, user_id):
        """Return the goal only if it exists and belongs to the user (FR-13)."""
        rows = store.find(cls.TABLE, goalId=goal_id, userId=user_id)
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def for_user(cls, user_id):
        """All goals of the user: active first, then the newest start date."""
        goals = [cls.from_row(row) for row in store.find(cls.TABLE, userId=user_id)]
        return sorted(goals, key=lambda g: (g.status != "active", g.start_date, g.goal_id), reverse=False)

    @classmethod
    def active_for_user(cls, user_id):
        return [goal for goal in cls.for_user(user_id) if goal.status == "active"]

    # ------------------------------------------------------------- updating
    def to_row(self):
        return {"userId": self.user_id, "goalType": self.goal_type, "targetValue": self.target_value,
                "startDate": self.start_date, "targetDate": self.target_date, "status": self.status}

    def save(self):
        if not store.update(self.TABLE, self.goal_id, self.to_row()):
            raise OSError("The goal no longer exists.")

    def set_status(self, status):
        if status not in self.STATUSES:
            raise ValueError(f"Unknown goal status: {status}")
        self.status = status
        self.save()

    def delete(self):
        store.delete(self.TABLE, self.goal_id)

    # ------------------------------------------------------------- progress
    @property
    def type_label(self):
        return self.TYPES.get(self.goal_type, {}).get("label", self.goal_type)

    @property
    def unit(self):
        return self.TYPES.get(self.goal_type, {}).get("unit", "")

    @property
    def direction(self):
        return self.TYPES.get(self.goal_type, {}).get("direction", "at_least")

    @property
    def is_active(self):
        return self.status == "active"

    def target_text(self):
        """The target in words, for example '3 workouts/week'."""
        value = self.target_value
        shown = int(value) if value is not None and float(value).is_integer() else value
        return f"{shown} {self.unit}".strip()

    def progress(self, today=None):
        """Progress toward this goal from the saved records.

        Returns a dictionary, or None when the stored dates cannot be read.
        The period runs from the start date to the target date, and stops at today.
        """
        today = today or date.today()
        try:
            start = date.fromisoformat(self.start_date)
            end = date.fromisoformat(self.target_date)
        except (TypeError, ValueError):
            return None
        if end > today:
            end = today
        if end < start:
            end = start
        days = (end - start).days + 1
        weeks = max(days / 7.0, 1 / 7.0)
        start_text, end_text = start.isoformat(), end.isoformat()

        records = 0
        if self.goal_type == "calorie_intake":
            totals = self._meal_totals(start_text, end_text)
            records = len(totals)  # only the days with recorded meals can be averaged honestly
            current = sum(totals.values()) / records if records else 0
        else:
            workouts = [w for w in Workout.for_user(self.user_id) if start_text <= w.date <= end_text]
            records = len(workouts)
            if self.goal_type == "workout_count":
                current = len(workouts) / weeks
            elif self.goal_type == "workout_minutes":
                current = sum(w.minutes or 0 for w in workouts) / weeks
            elif self.goal_type == "calories_burned":
                current = sum(w.calories or 0 for w in workouts) / weeks
            else:
                return None
        return self._summary(current, days, weeks, records, start, end)

    def _summary(self, current, days, weeks, records, start, end):
        target = self.target_value or 0
        current = round(current, 1)
        if not records:  # nothing recorded yet, so nothing has been met
            met, percent = False, 0.0
        elif self.direction == "at_most":
            met = current <= target
            percent = 100.0 if current <= target else (100.0 * target / current if current else 100.0)
        else:
            met = current >= target
            percent = 100.0 * current / target if target else 0.0
        return {
            "current": current, "target": target, "unit": self.unit, "met": met,
            "percent": max(0.0, min(100.0, round(percent, 1))),
            "days": days, "weeks": round(weeks, 1), "records": records,
            "start": start.isoformat(), "end": end.isoformat(),
        }

    def _meal_totals(self, start_text, end_text):
        """Total calories per recorded day between the two dates (FR-10 values)."""
        totals = {}
        for row in store.find(Meal.TABLE, userId=self.user_id):
            meal = Meal.from_row(row)
            if start_text <= meal.date <= end_text:
                totals[meal.date] = totals.get(meal.date, 0) + meal.total()
        return totals

