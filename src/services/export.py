"""RecordExport: the signed-in user's own records as one CSV file (FR-24).

The export crosses five repositories, and it is the only feature that reads them all at
once. It lives in a service for that reason: the controller asks for rows or for the CSV
text and never touches a model query, and the view only turns the text into a download.

This is the one place outside src/repositories/ that uses the `csv` module, and it uses it
on a string in memory: it never opens, reads or writes a data file.
"""
import csv
import io
from datetime import date

from models.goal import Goal
from models.meal import Meal
from models.measurement import Measurement
from models.routine import Routine
from models.workout import Workout
from services import units

# One row per recorded value, so every record type fits the same file.
COLUMNS = ("record_type", "record_id", "date", "field", "value", "unit")

RECORD_TYPES = ("workout", "meal", "food_item", "goal", "routine", "routine_exercise", "measurement")

LABELS = {
    "workout": "Workouts",
    "meal": "Meals",
    "food_item": "Food items",
    "goal": "Goals",
    "routine": "Routines",
    "routine_exercise": "Routine exercises",
    "measurement": "Body measurements",
}


class RecordExport:
    def __init__(self, user):
        self.user = user
        self.system = units.normalise(getattr(user, "units", None))

    # ------------------------------------------------------------- reading
    def rows(self):
        """Every row of the export: one row per value of every record the user owns."""
        rows = []
        for build in (self._workouts, self._meals, self._goals, self._routines, self._measurements):
            rows.extend(build())
        return rows

    def counts(self):
        """How many records of each type the export holds, for the page's summary."""
        counts = {record_type: 0 for record_type in RECORD_TYPES}
        seen = set()
        for row in self.rows():
            key = (row["record_type"], row["record_id"])
            if key in seen:
                continue
            seen.add(key)
            counts[row["record_type"]] += 1
        return counts

    # ------------------------------------------------------------- writing
    def to_csv(self):
        """The whole export as CSV text, with a header row."""
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=COLUMNS, extrasaction="ignore",
                                lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(self.rows())
        return buffer.getvalue()

    @staticmethod
    def filename(today=None):
        """The name the browser saves the file under."""
        return f"health-tracker-export-{(today or date.today()).isoformat()}.csv"

    # --------------------------------------------------------- record types
    def _workouts(self):
        rows = []
        for workout in Workout.for_user(self.user.user_id):
            rows.extend([
                self._row("workout", workout.workout_id, workout.date, "activity", workout.activity),
                self._row("workout", workout.workout_id, workout.date, "minutes", workout.minutes, "minutes"),
                self._row("workout", workout.workout_id, workout.date, "intensity", workout.intensity),
                self._row("workout", workout.workout_id, workout.date, "calories", workout.calories, "kcal"),
                self._row("workout", workout.workout_id, workout.date, "reps", workout.reps),
                self._row("workout", workout.workout_id, workout.date, "notes", workout.notes),
            ])
        return rows

    def _meals(self):
        rows = []
        for meal in Meal.for_user(self.user.user_id):
            items = meal.items()
            rows.extend([
                self._row("meal", meal.meal_id, meal.date, "meal_type", meal.meal_type),
                self._row("meal", meal.meal_id, meal.date, "food_items", len(items), "items"),
                self._row("meal", meal.meal_id, meal.date, "calories", meal.total(), "kcal"),
            ])
            for item in items:
                rows.extend([
                    self._row("food_item", item.item_id, meal.date, "food", item.name),
                    self._row("food_item", item.item_id, meal.date, "quantity", item.quantity),
                    self._row("food_item", item.item_id, meal.date, "serving", item.serving),
                    self._row("food_item", item.item_id, meal.date, "calories", item.calories, "kcal"),
                ])
        return rows

    def _goals(self):
        rows = []
        for goal in Goal.for_user(self.user.user_id):
            rows.extend([
                self._row("goal", goal.goal_id, goal.start_date, "goal_type", goal.type_label),
                self._row("goal", goal.goal_id, goal.start_date, "target", goal.target_value, goal.unit),
                self._row("goal", goal.goal_id, goal.start_date, "status", goal.status),
                self._row("goal", goal.goal_id, goal.start_date, "target_date", goal.target_date),
            ])
        return rows

    def _routines(self):
        rows = []
        for routine in Routine.for_user(self.user.user_id):
            rows.extend([
                self._row("routine", routine.routine_id, routine.created_date, "title", routine.title),
                self._row("routine", routine.routine_id, routine.created_date, "description",
                          routine.description),
                self._row("routine", routine.routine_id, routine.created_date, "published",
                          "yes" if routine.is_published else "no"),
            ])
            for exercise in routine.exercises():
                rows.extend([
                    self._row("routine_exercise", exercise.exercise_id, routine.created_date,
                              "exercise", exercise.name),
                    self._row("routine_exercise", exercise.exercise_id, routine.created_date,
                              "sets", exercise.sets),
                    self._row("routine_exercise", exercise.exercise_id, routine.created_date,
                              "reps", exercise.reps),
                    self._row("routine_exercise", exercise.exercise_id, routine.created_date,
                              "minutes", exercise.minutes, "minutes"),
                ])
        return rows

    def _measurements(self):
        """Body measurements, in the user's own units (FR-21)."""
        rows = []
        for entry in Measurement.for_user(self.user.user_id):
            rows.append(self._row("measurement", entry.measurement_id, entry.date, "weight",
                                  _number(entry.weight_kg, units.from_kg, self.system),
                                  units.label("weight", self.system)))
            for field, name in (("waist_cm", "waist"), ("chest_cm", "chest"), ("hips_cm", "hips")):
                rows.append(self._row("measurement", entry.measurement_id, entry.date, name,
                                      _number(getattr(entry, field), units.from_cm, self.system),
                                      units.label("length", self.system)))
            rows.append(self._row("measurement", entry.measurement_id, entry.date, "notes", entry.notes))
        return rows

    # ------------------------------------------------------------- helpers
    @staticmethod
    def _row(record_type, record_id, day, field, value, unit=""):
        return {"record_type": record_type, "record_id": record_id, "date": day or "",
                "field": field, "value": "" if value is None else value, "unit": unit}


def _number(stored, convert, system):
    """A stored metric value in the user's system, rounded, or empty when not recorded."""
    return "" if stored is None else round(convert(stored, system), 1)
