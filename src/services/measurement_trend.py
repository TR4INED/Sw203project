"""MeasurementTrend: the series behind the body-measurement chart (FR-22).

One place turns the logged entries into the points a chart draws, so the page, the
caption and the change since the first entry all come from the same numbers. Values are
converted to the user's unit system here, through services/units.py (FR-21).
"""
from datetime import datetime

from services import units


class MeasurementTrend:
    # What the chart can show: the stored field, its label, and the kind of measurement.
    METRICS = (
        ("weight_kg", "Weight", "weight"),
        ("waist_cm", "Waist", "length"),
        ("chest_cm", "Chest", "length"),
        ("hips_cm", "Hips", "length"),
    )
    DEFAULT_METRIC = "weight_kg"
    LIMIT = 12  # the chart shows the most recent entries, which is what a trend needs

    @classmethod
    def keys(cls):
        return tuple(key for key, _, _ in cls.METRICS)

    @classmethod
    def metric(cls, key):
        """(field, label, kind) for a metric key, or the default metric's when unknown."""
        for entry in cls.METRICS:
            if entry[0] == key:
                return entry
        return cls.METRICS[0]

    @classmethod
    def chart(cls, measurements, key=None, system=None, limit=None):
        """The chart for one metric: points oldest first, scaled between lowest and highest.

        `measurements` is the user's entries, newest first, as the repository returns them.
        """
        field, label, kind = cls.metric(key or cls.DEFAULT_METRIC)
        limit = limit or cls.LIMIT
        recorded = [entry for entry in measurements if getattr(entry, field) is not None][:limit]
        chart = {"key": field, "label": label, "kind": kind, "unit": units.label(kind, system),
                 "points": [], "has_data": bool(recorded), "count": len(recorded),
                 "lowest": None, "highest": None, "change": None, "direction": "",
                 "caption": ""}
        if not recorded:
            chart["caption"] = f"No {label.lower()} has been recorded yet."
            return chart

        points = []
        for entry in reversed(recorded):  # the repository gives newest first; a chart reads left to right
            stored = getattr(entry, field)
            value = _in_user_units(stored, kind, system)
            points.append({"date": entry.date, "label": _short_date(entry.date), "value": value,
                           "display": _format(stored, kind, system)})
        values = [point["value"] for point in points]
        low, high = min(values), max(values)
        for point in points:
            # Scaled between the lowest and highest value in the period, so a real change
            # is visible; a flat period draws every bar the same height.
            point["percent"] = 50.0 if high == low else round(8 + 92 * (point["value"] - low) / (high - low), 1)

        change = round(values[-1] - values[0], 1)
        chart.update({
            "points": points, "lowest": min(points, key=lambda p: p["value"]),
            "highest": max(points, key=lambda p: p["value"]), "change": change,
            "direction": "down" if change < 0 else ("up" if change > 0 else "flat"),
        })
        chart["caption"] = cls._caption(label, chart["unit"], points, change)
        return chart

    @staticmethod
    def _caption(label, unit, points, change):
        first, last = points[0], points[-1]
        if len(points) == 1:
            return (f"One {label.lower()} entry so far: {last['display']} on {last['date']}. "
                    "Log another to start the trend.")
        if change == 0:
            trend = "no change"
        elif change < 0:
            trend = f"down {units.trim(abs(change))} {unit}"
        else:
            trend = f"up {units.trim(change)} {unit}"
        return (f"{len(points)} entries from {first['date']} to {last['date']}: "
                f"{first['display']} to {last['display']} ({trend}). "
                "Bars are scaled between the lowest and highest value in this period.")


def _in_user_units(stored, kind, system):
    """A stored metric value as a number in the user's system."""
    if kind == "weight":
        return round(units.from_kg(stored, system), 1)
    return round(units.from_cm(stored, system), 1)


def _format(stored, kind, system):
    """A stored metric value with its unit label, for the page."""
    if kind == "weight":
        return units.format_weight(stored, system)
    return units.format_length(stored, system)


def _short_date(text):
    """'2026-12-01' as '1 Dec'; the stored text unchanged when it cannot be read."""
    try:
        return f"{datetime.strptime(text, '%Y-%m-%d').day} {datetime.strptime(text, '%Y-%m-%d').strftime('%b')}"
    except (TypeError, ValueError):
        return text or ""
