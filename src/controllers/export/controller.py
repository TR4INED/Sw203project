"""ExportController: show what an export holds and send it as one CSV file (FR-24)."""
from flask import flash, redirect, url_for

from controllers.common.auth_utils import current_user
from services.export import LABELS, RECORD_TYPES, RecordExport
from views.export_view import ExportView


class ExportController:
    # ---------------------------------------------------------------- FR-24
    def index(self):
        user = current_user()
        export = RecordExport(user)
        try:
            counts = export.counts()
            available = True
        except OSError:
            flash("Your records could not be read, so the export cannot be prepared right now.", "error")
            counts, available = {record_type: 0 for record_type in RECORD_TYPES}, False
        return ExportView.index_page(user, counts, sum(counts.values()),
                                     RecordExport.filename(), LABELS, available)

    def download(self):
        user = current_user()
        try:
            text = RecordExport(user).to_csv()
        except OSError:
            flash("Your records could not be read, so the file could not be created.", "error")
            return redirect(url_for("export.index"))
        return ExportView.download_response(text, RecordExport.filename())
