"""MeasurementRepository: every read and write of measurements.csv (FR-22)."""
from models.measurement import Measurement

from .base import CsvRepository, to_float, to_int
from .csv_store import TableSpec


class MeasurementRepository(CsvRepository):
    table = TableSpec(
        "measurements.csv",
        ["measurementId", "userId", "date", "weightKg", "waistCm", "chestCm", "hipsCm", "notes"],
        "measurementId",
    )

    # ------------------------------------------------------------- queries
    def get(self, measurement_id):
        rows = self._find(measurementId=measurement_id)
        return self._to_entity(rows[0]) if rows else None

    def get_for_user(self, measurement_id, user_id):
        """The entry only if it exists and belongs to the user."""
        rows = self._find(measurementId=measurement_id, userId=user_id)
        return self._to_entity(rows[0]) if rows else None

    def for_user(self, user_id):
        """Every entry of the user, newest date first."""
        entries = [self._to_entity(row) for row in self._find(userId=user_id)]
        return sorted(entries, key=lambda entry: (entry.date, entry.measurement_id), reverse=True)

    def for_user_on(self, user_id, date):
        """The user's entries on one date, oldest first."""
        entries = [self._to_entity(row) for row in self._find(userId=user_id, date=date)]
        return sorted(entries, key=lambda entry: entry.measurement_id)

    def latest_for_user(self, user_id):
        """The newest entry of the user, or None."""
        entries = self.for_user(user_id)
        return entries[0] if entries else None

    # -------------------------------------------------------------- writes
    def add(self, user_id, date, weight_kg, waist_cm=None, chest_cm=None, hips_cm=None, notes=""):
        row = {"userId": user_id, "date": date, "weightKg": _text(weight_kg),
               "waistCm": _text(waist_cm), "chestCm": _text(chest_cm),
               "hipsCm": _text(hips_cm), "notes": notes}
        return self.get(self._add(row))

    def save(self, measurement):
        return self._update(measurement.measurement_id, self._to_row(measurement))

    def delete(self, measurement_id):
        return self._delete(measurement_id)

    # ------------------------------------------------------------- mapping
    @staticmethod
    def _to_row(measurement):
        return {"userId": measurement.user_id, "date": measurement.date,
                "weightKg": _text(measurement.weight_kg), "waistCm": _text(measurement.waist_cm),
                "chestCm": _text(measurement.chest_cm), "hipsCm": _text(measurement.hips_cm),
                "notes": measurement.notes}

    @classmethod
    def _to_entity(cls, row):
        return Measurement(
            to_int(row["measurementId"]), to_int(row["userId"]), row.get("date", ""),
            to_float(row.get("weightKg")), to_float(row.get("waistCm")),
            to_float(row.get("chestCm")), to_float(row.get("hipsCm")), row.get("notes", ""),
        )


def _text(value):
    """An optional number as the text the file holds: empty when it was not recorded."""
    return "" if value is None else value
