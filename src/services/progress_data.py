"""ProgressData: the series behind the progress charts (FR-14)."""
from datetime import date, timedelta

from models.csv_store import store
from models.meal import Meal
from models.workout import Workout


class ProgressData:
    PERIODS = ("weekly", "daily")
    RANGES = {"weekly": (4, 8, 12), "daily": (7, 14, 30)}
    DEFAULT_RANGE = {"weekly": 8, "daily": 14}

    # -------------------------------------------------------------- series
    @classmethod
    def series(cls, user_id, period, count, today=None):
        """One bucket per week (or per day), oldest first, ending with the current one."""
        today = today or date.today()
        workouts = Workout.for_user(user_id)
        intake = cls.intake_by_date(user_id)
        if period == "daily":
            return [cls._bucket(workouts, intake, today - timedelta(days=offset),
                                today - timedelta(days=offset), "day")
                    for offset in range(count - 1, -1, -1)]
        buckets = []
        for index in range(count - 1, -1, -1):
            end = today - timedelta(days=7 * index)
            buckets.append(cls._bucket(workouts, intake, end - timedelta(days=6), end, "week"))
        return buckets

    @staticmethod
    def _bucket(workouts, intake, start, end, kind):
        start_text, end_text = start.isoformat(), end.isoformat()
        in_range = [w for w in workouts if start_text <= w.date <= end_text]
        recorded = [day for day in intake if start_text <= day <= end_text]
        if kind == "day":
            label = f"{start.day} {start.strftime('%b')}"
        else:
            label = f"{start.day} {start.strftime('%b')} - {end.day} {end.strftime('%b')}"
        return {
            "label": label, "start": start_text, "end": end_text,
            "workouts": len(in_range),
            "minutes": sum(w.minutes or 0 for w in in_range),
            "calories": round(sum(w.calories for w in in_range if w.calories is not None), 1),
            "intake": sum(intake[day] for day in recorded),
            "days_recorded": len(recorded),
        }

    @staticmethod
    def intake_by_date(user_id):
        """Total calories per recorded day, using the same values as the daily total (FR-10)."""
        totals = {}
        for row in store.find(Meal.TABLE, userId=user_id):
            meal = Meal.from_row(row)
            totals[meal.date] = totals.get(meal.date, 0) + meal.total()
        return totals

    # ---------------------------------------------------------------- bars
    @classmethod
    def bars(cls, buckets, key, decimals=0):
        """Bar geometry for one metric, scaled to the largest bucket so the shape is readable."""
        values = [bucket[key] for bucket in buckets]
        top = max(values) if values else 0
        bars = []
        for bucket, value in zip(buckets, values):
            percent = round(100.0 * value / top, 1) if top else 0.0
            bars.append({"label": bucket["label"], "value": value, "percent": percent,
                         # a bar that is there but tiny still shows, an empty one shows nothing
                         "height": max(percent, 1.5) if value else 0.0,
                         "display": cls._number(value, decimals)})
        return bars

    @staticmethod
    def _number(value, decimals=0):
        return f"{value:.{decimals}f}" if decimals else f"{value:.0f}"

    @staticmethod
    def activity_totals(user_id, buckets):
        """Workouts per activity across the whole charted period, most frequent first (FR-14)."""
        if not buckets:
            return []
        start, end = buckets[0]["start"], buckets[-1]["end"]
        totals = {}
        for workout in Workout.for_user(user_id):
            if start <= workout.date <= end:
                entry = totals.setdefault(workout.activity,
                                          {"activity": workout.activity, "count": 0, "minutes": 0})
                entry["count"] += 1
                entry["minutes"] += workout.minutes or 0
        return sorted(totals.values(), key=lambda item: (-item["count"], item["activity"]))

    @staticmethod
    def has_data(buckets):
        return any(bucket["workouts"] or bucket["days_recorded"] for bucket in buckets)
