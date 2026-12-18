"""Measurement: one body-measurement entry for a date (FR-22).

The record lives in measurements.csv, but this class never touches the file: it asks the
repository for it. Every value is stored in metric (kilograms and centimetres); the pages
show it in the unit system the user chose (FR-21), and services/units.py does that
conversion.
"""


def _repositories():
    from repositories import current
    return current()


class Measurement:
    # The four things an entry can record, in the order the pages show them. The third
    # item is the kind of measurement, which services/units.py uses to pick a label.
    FIELDS = (
        ("weight_kg", "Weight", "weight"),
        ("waist_cm", "Waist", "length"),
        ("chest_cm", "Chest", "length"),
        ("hips_cm", "Hips", "length"),
    )
    NOTES_MAX = 200

    def __init__(self, measurement_id, user_id, date, weight_kg=None, waist_cm=None,
                 chest_cm=None, hips_cm=None, notes=""):
        self.measurement_id = measurement_id
        self.user_id = user_id
        self.date = date
        self.weight_kg = weight_kg
        self.waist_cm = waist_cm
        self.chest_cm = chest_cm
        self.hips_cm = hips_cm
        self.notes = notes

    # -------------------------------------------------------------- queries
    @classmethod
    def create(cls, user_id, date, weight_kg, waist_cm=None, chest_cm=None, hips_cm=None, notes=""):
        return _repositories().measurements.add(
            user_id, date, weight_kg, waist_cm, chest_cm, hips_cm, notes)

    @classmethod
    def get(cls, measurement_id):
        return _repositories().measurements.get(measurement_id)

    @classmethod
    def get_for_user(cls, measurement_id, user_id):
        """Return the entry only if it exists and belongs to the user."""
        return _repositories().measurements.get_for_user(measurement_id, user_id)

    @classmethod
    def for_user(cls, user_id):
        """Every entry of the user, newest first."""
        return _repositories().measurements.for_user(user_id)

    @classmethod
    def for_user_on(cls, user_id, date):
        """The user's entries on one date: one per date is the rule this feature keeps."""
        return _repositories().measurements.for_user_on(user_id, date)

    @classmethod
    def latest_for_user(cls, user_id):
        """The most recent entry, or None when nothing is logged yet."""
        return _repositories().measurements.latest_for_user(user_id)

    # ------------------------------------------------------------ behaviour
    def values(self):
        """Every recorded value as a dictionary: {field: number or None}."""
        return {field: getattr(self, field) for field, _, _ in self.FIELDS}

    def has_circumferences(self):
        return any(getattr(self, field) is not None
                   for field, _, kind in self.FIELDS if kind == "length")

    def save(self):
        if not _repositories().measurements.save(self):
            raise OSError("The measurement no longer exists.")

    def delete(self):
        _repositories().measurements.delete(self.measurement_id)
