"""Goal progress measurement, one strategy per goal type (FR-12 to FR-15).

A goal measures progress differently depending on what it counts: workouts per week,
minutes per week, calories burned per week, or the average daily calorie intake. Each of
those is a Strategy object here, so a new goal type is a new class and one entry in
STRATEGIES, instead of another branch inside the goal model.
"""
from datetime import date

from models.meal import Meal
from models.workout import Workout


class ProgressPeriod:
    """The stretch of time a goal is measured over, with the records inside it.

    The records are read once and reused, and only the kind a goal type needs is read.
    """

    def __init__(self, user_id, start, end):
        self.user_id = user_id
        self.start = start
        self.end = end
        self.start_text = start.isoformat()
        self.end_text = end.isoformat()
        self._workouts = None
        self._meal_totals = None

    @property
    def days(self):
        return (self.end - self.start).days + 1

    @property
    def weeks(self):
        return max(self.days / 7.0, 1 / 7.0)

    def workouts(self):
        """The user's workouts inside the period."""
        if self._workouts is None:
            self._workouts = [workout for workout in Workout.for_user(self.user_id)
                              if self.start_text <= workout.date <= self.end_text]
        return self._workouts

    def meal_totals(self):
        """Total calories per recorded day inside the period (FR-10 values)."""
        if self._meal_totals is None:
            totals = {}
            for meal in Meal.for_user(self.user_id):
                if self.start_text <= meal.date <= self.end_text:
                    totals[meal.date] = totals.get(meal.date, 0) + meal.total()
            self._meal_totals = totals
        return self._meal_totals


class GoalProgressStrategy:
    """How one goal type measures its current value over a period."""

    def measure(self, period):
        """Return (current value, number of records) for the period."""
        raise NotImplementedError


class WorkoutsPerWeek(GoalProgressStrategy):
    """A count of workouts, per week of the period."""

    def measure(self, period):
        workouts = period.workouts()
        return len(workouts) / period.weeks, len(workouts)


class MinutesPerWeek(GoalProgressStrategy):
    """Minutes of exercise, per week of the period."""

    def measure(self, period):
        workouts = period.workouts()
        return sum(workout.minutes or 0 for workout in workouts) / period.weeks, len(workouts)


class CaloriesBurnedPerWeek(GoalProgressStrategy):
    """Estimated calories burned, per week of the period."""

    def measure(self, period):
        workouts = period.workouts()
        return sum(workout.calories or 0 for workout in workouts) / period.weeks, len(workouts)


class AverageDailyIntake(GoalProgressStrategy):
    """Average calories per recorded day.

    Only the days with recorded meals are averaged, because counting unrecorded days as
    zero would report a target as met when nothing was logged.
    """

    def measure(self, period):
        totals = period.meal_totals()
        records = len(totals)
        return (sum(totals.values()) / records if records else 0), records


STRATEGIES = {
    "workout_count": WorkoutsPerWeek(),
    "workout_minutes": MinutesPerWeek(),
    "calories_burned": CaloriesBurnedPerWeek(),
    "calorie_intake": AverageDailyIntake(),
}


def strategy_for(goal_type):
    """The strategy for a goal type, or None when the type is not supported."""
    return STRATEGIES.get(goal_type)


def measure_progress(goal, today=None):
    """Progress toward a goal from the saved records.

    Returns a dictionary, or None when the stored dates cannot be read or the goal type
    has no strategy.
    """
    today = today or date.today()
    try:
        start = date.fromisoformat(goal.start_date)
        end = date.fromisoformat(goal.target_date)
    except (TypeError, ValueError):
        return None
    if end > today:
        end = today
    if end < start:
        end = start

    strategy = strategy_for(goal.goal_type)
    if strategy is None:
        return None
    period = ProgressPeriod(goal.user_id, start, end)
    current, records = strategy.measure(period)
    return _summary(goal, current, records, period)


def _summary(goal, current, records, period):
    """The progress dictionary the pages show, including whether the target is met."""
    target = goal.target_value or 0
    current = round(current, 1)
    if not records:  # nothing recorded yet, so nothing has been met
        met, percent = False, 0.0
    elif goal.direction == "at_most":
        met = current <= target
        percent = 100.0 if current <= target else (100.0 * target / current if current else 100.0)
    else:
        met = current >= target
        percent = 100.0 * current / target if target else 0.0
    return {
        "current": current, "target": target, "unit": goal.unit, "met": met,
        "percent": max(0.0, min(100.0, round(percent, 1))),
        "days": period.days, "weeks": round(period.weeks, 1), "records": records,
        "start": period.start_text, "end": period.end_text,
    }
