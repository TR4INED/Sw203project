"""ExportView: the export page and the CSV download response."""
from flask import Response, render_template

from services import units


class ExportView:
    @staticmethod
    def index_page(user, counts, total, filename, labels, available=True):
        system = units.normalise(user.units)
        return render_template("export/index.html", user=user, counts=counts, total=total,
                               filename=filename, labels=labels, available=available,
                               unit_labels=units.labels(system))

    @staticmethod
    def download_response(text, filename):
        """The CSV as a file download: the browser saves it instead of rendering it."""
        return Response(text, mimetype="text/csv", headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Type": "text/csv; charset=utf-8",
        })
