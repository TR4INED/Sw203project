"""CsvStore: the only class that reads and writes the CSV files.

It knows nothing about users, workouts or goals: it is a small table store, and every
repository in this package is built on top of it.
"""
import csv
import os
import threading
from collections import namedtuple

# Describes one CSV file: its name, its columns, and the name of its ID column.
TableSpec = namedtuple("TableSpec", ["filename", "fields", "id_field"])


class CsvStore:
    def __init__(self, data_dir=None):
        self.data_dir = data_dir
        self._lock = threading.RLock()

    def configure(self, data_dir):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def _path(self, table):
        return os.path.join(self.data_dir, table.filename)

    def _ensure(self, table):
        if not os.path.exists(self._path(table)):
            os.makedirs(self.data_dir, exist_ok=True)
            self._write_all(table, [])

    def _write_all(self, table, rows):
        path = self._path(table)
        temp_path = path + ".tmp"
        with open(temp_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=table.fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temp_path, path)

    def read_all(self, table):
        """Return every row of the file as a list of dictionaries (all values are text)."""
        with self._lock:
            self._ensure(table)
            with open(self._path(table), newline="", encoding="utf-8") as handle:
                return [dict(row) for row in csv.DictReader(handle)]

    def find(self, table, **criteria):
        """Return the rows whose columns equal the given values."""
        wanted = {key: str(value) for key, value in criteria.items()}
        return [row for row in self.read_all(table)
                if all(str(row.get(key, "")) == value for key, value in wanted.items())]

    def next_id(self, table):
        ids = [int(row[table.id_field]) for row in self.read_all(table)
               if (row.get(table.id_field) or "").isdigit()]
        return max(ids, default=0) + 1

    def append(self, table, row):
        """Add a row with a new ID and return that ID."""
        with self._lock:
            rows = self.read_all(table)
            new_id = self.next_id(table)
            new_row = {field: row.get(field, "") for field in table.fields}
            new_row[table.id_field] = new_id
            rows.append(new_row)
            self._write_all(table, rows)
            return new_id

    def update(self, table, id_value, changes):
        """Change columns of the row with the given ID. Return True if the row exists."""
        with self._lock:
            rows = self.read_all(table)
            found = False
            for row in rows:
                if str(row.get(table.id_field)) == str(id_value):
                    for key, value in changes.items():
                        if key in table.fields and key != table.id_field:
                            row[key] = "" if value is None else value
                    found = True
            if found:
                self._write_all(table, rows)
            return found

    def delete(self, table, id_value):
        """Delete the row with the given ID. Return True if a row was removed."""
        return self.delete_where(table, table.id_field, id_value) > 0

    def delete_where(self, table, field, value):
        """Delete every row whose column equals the value. Return how many were removed."""
        with self._lock:
            rows = self.read_all(table)
            kept = [row for row in rows if str(row.get(field)) != str(value)]
            removed = len(rows) - len(kept)
            if removed:
                self._write_all(table, kept)
            return removed
