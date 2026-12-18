"""MeasurementView: the body-measurement page, its form and the delete confirmation."""
from datetime import date

from flask import render_template

from services import units


class MeasurementView:
    @staticmethod
    def list_page(measurements, chart, metrics, selected, system):
        return render_template("measurements/list.html", measurements=measurements, chart=chart,
                               metrics=metrics, selected=selected, system=system,
                               unit_labels=units.labels(system))

    @staticmethod
    def form_page(title="Log body measurements", errors=None, form=None, system=None):
        return render_template("measurements/form.html", title=title, errors=errors or [],
                               form=form or {}, system=units.normalise(system),
                               unit_labels=units.labels(system), today=date.today().isoformat())

    @staticmethod
    def confirm_delete_page(measurement, system):
        return render_template("measurements/confirm_delete.html", measurement=measurement,
                               system=units.normalise(system))
