"""CsvRepository: the behaviour every repository in this package shares."""


def to_float(value):
    """The value as a float, or None when it is missing or not a number."""
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def to_int(value):
    """The value as a whole number, or None when it is missing or not a number."""
    try:
        return int(float(value)) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


class CsvRepository:
    """One CSV file, seen as a collection of records.

    A subclass sets ``table`` and adds the queries its domain needs. Everything that
    touches the file is in this class and in CsvStore, so no other layer of the
    application knows how the records are stored or which columns they use.
    """

    table = None

    def __init__(self, store):
        if self.table is None:
            raise NotImplementedError("A repository needs a table.")
        self._store = store

    # -- helpers used by the queries in the subclasses ---------------------
    def _rows(self):
        """Every row of the file, as dictionaries."""
        return self._store.read_all(self.table)

    def _find(self, **criteria):
        """The rows whose columns equal the given values."""
        return self._store.find(self.table, **criteria)

    def _add(self, row):
        """Append a row and return its new ID."""
        return self._store.append(self.table, row)

    def _update(self, id_value, changes):
        """Change the columns of one row. True when the row exists."""
        return self._store.update(self.table, id_value, changes)

    def _delete(self, id_value):
        """Delete one row. True when a row was removed."""
        return self._store.delete(self.table, id_value)

    def _delete_where(self, field, value):
        """Delete every row whose column equals the value. Returns how many were removed."""
        return self._store.delete_where(self.table, field, value)
