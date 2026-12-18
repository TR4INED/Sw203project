"""Goal: one fitness goal and the progress made toward it.

The record lives in goals.csv, but this class never touches the file: it asks the
repository for it. How progress is measured depends on the goal type, so the measuring
itself is a set of strategies in services/goal_progress.py.
"""
from datetime import timedelta


def _repositories():
    from repositories import current
    return current()


class Goal:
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
        return _repositories().goals.add(user_id, goal_type, target_value, start_date, target_date)

    @classmethod
    def default_target_date(cls, start):
        """The target date used when the user does not give one."""
        return (start + timedelta(days=cls.DEFAULT_DAYS)).isoformat()

    # -------------------------------------------------------------- reading
    @classmethod
    def get(cls, goal_id):
        return _repositories().goals.get(goal_id)

    @classmethod
    def get_for_user(cls, goal_id, user_id):
        """Return the goal only if it exists and belongs to the user (FR-13)."""
        return _repositories().goals.get_for_user(goal_id, user_id)

    @classmethod
    def for_user(cls, user_id):
        """All goals of the user: active first, then the oldest start date."""
        return _repositories().goals.for_user(user_id)

    @classmethod
    def active_for_user(cls, user_id):
        return _repositories().goals.active_for_user(user_id)

    # ------------------------------------------------------------- updating
    def save(self):
        if not _repositories().goals.save(self):
            raise OSError("The goal no longer exists.")

    def set_status(self, status):
        if status not in self.STATUSES:
            raise ValueError(f"Unknown goal status: {status}")
        self.status = status
        self.save()

    def delete(self):
        _repositories().goals.delete(self.goal_id)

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

        Returns a dictionary, or None when the stored dates cannot be read. The period
        runs from the start date to the target date, and stops at today.
        """
        from services.goal_progress import measure_progress
        return measure_progress(self, today)
