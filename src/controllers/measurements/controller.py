"""MeasurementController: log body measurements and chart the trend (FR-22).

Values arrive in the unit system the user chose and are stored in metric; the trend
service and the templates show them back in the user's system (FR-21).
"""
from datetime import date

from flask import flash, redirect, request, url_for

from controllers.common.auth_utils import current_user
from controllers.common.form_utils import parse_date, parse_number
from models.measurement import Measurement
from services import units
from services.measurement_trend import MeasurementTrend
from views.measurement_view import MeasurementView


class MeasurementController:
    # ---------------------------------------------------------------- FR-22
    def index(self):
        user = current_user()
        selected = self._selected_metric(request.args.get("metric"))
        try:
            measurements = Measurement.for_user(user.user_id)
        except OSError:
            flash("Your body measurements are temporarily unavailable. Please try again later.", "error")
            measurements = []
        chart = MeasurementTrend.chart(measurements, selected, user.units)
        return MeasurementView.list_page(measurements, chart, MeasurementTrend.METRICS,
                                         selected, user.units)

    def create(self):
        user = current_user()
        if request.method == "GET":
            return MeasurementView.form_page(form={"date": date.today().isoformat()}, system=user.units)
        clean, errors = self._validate(request.form, user)
        if errors:
            return MeasurementView.form_page(errors=errors, form=request.form, system=user.units), 400
        try:
            already_logged = Measurement.for_user_on(user.user_id, clean["date"])
        except OSError:
            errors = ["Your measurements could not be read. Please try again."]
            return MeasurementView.form_page(errors=errors, form=request.form, system=user.units), 500
        if already_logged:
            errors = [f"You already logged measurements for {clean['date']}. "
                      "Edit that entry instead of adding a second one for the same date."]
            return MeasurementView.form_page(errors=errors, form=request.form, system=user.units), 400
        try:
            Measurement.create(user.user_id, clean["date"], clean["weight_kg"], clean["waist_cm"],
                               clean["chest_cm"], clean["hips_cm"], clean["notes"])
        except OSError:
            errors = ["The measurements could not be saved. Please try again."]
            return MeasurementView.form_page(errors=errors, form=request.form, system=user.units), 500
        flash("Body measurements saved.", "success")
        return redirect(url_for("measurement.index"))

    def edit(self, measurement_id):
        user = current_user()
        measurement = Measurement.get_for_user(measurement_id, user.user_id)
        if measurement is None:
            flash("That measurement entry was not found.", "error")
            return redirect(url_for("measurement.index"))
        if request.method == "GET":
            return MeasurementView.form_page(title="Edit body measurements",
                                             form=self._form_for(measurement, user.units),
                                             system=user.units)
        clean, errors = self._validate(request.form, user)
        if errors:
            return MeasurementView.form_page(title="Edit body measurements", errors=errors,
                                             form=request.form, system=user.units), 400
        same_day = [entry for entry in self._read_on(user, clean["date"], errors)
                    if entry.measurement_id != measurement.measurement_id]
        if same_day:
            errors = [f"Another entry already exists for {clean['date']}. "
                      "Only one entry per date can be kept."]
            return MeasurementView.form_page(title="Edit body measurements", errors=errors,
                                             form=request.form, system=user.units), 400
        measurement.date = clean["date"]
        measurement.weight_kg, measurement.waist_cm = clean["weight_kg"], clean["waist_cm"]
        measurement.chest_cm, measurement.hips_cm = clean["chest_cm"], clean["hips_cm"]
        measurement.notes = clean["notes"]
        try:
            measurement.save()
        except OSError:
            errors = ["The measurements could not be updated. Your previous values were kept."]
            return MeasurementView.form_page(title="Edit body measurements", errors=errors,
                                             form=request.form, system=user.units), 500
        flash("Body measurements updated.", "success")
        return redirect(url_for("measurement.index"))

    def delete(self, measurement_id):
        user = current_user()
        measurement = Measurement.get_for_user(measurement_id, user.user_id)
        if measurement is None:
            flash("That measurement entry was not found.", "error")
            return redirect(url_for("measurement.index"))
        if request.method == "GET":
            return MeasurementView.confirm_delete_page(measurement, user.units)
        try:
            measurement.delete()
        except OSError:
            flash("The measurement entry could not be deleted. Please try again.", "error")
            return redirect(url_for("measurement.index"))
        flash("Measurement entry deleted.", "success")
        return redirect(url_for("measurement.index"))

    # ------------------------------------------------------------ helpers
    def _read_on(self, user, day, errors):
        """The user's entries on a date; a read failure is reported and treated as empty."""
        try:
            return Measurement.for_user_on(user.user_id, day)
        except OSError:
            errors.append("Your measurements could not be read. Please try again.")
            return []

    def _selected_metric(self, requested):
        """The metric to chart, from the query string (FR-22 invalid-metric scenario)."""
        text = (requested or "").strip()
        if not text:
            return MeasurementTrend.DEFAULT_METRIC
        if text not in MeasurementTrend.keys():
            flash("Choose a measurement to chart: weight, waist, chest or hips.", "error")
            return MeasurementTrend.DEFAULT_METRIC
        return text

    @staticmethod
    def _form_for(measurement, system):
        """The edit form, with the stored values shown in the user's own units."""
        form = {"date": measurement.date, "notes": measurement.notes}
        for field, _, kind in Measurement.FIELDS:
            stored = getattr(measurement, field)
            key = field.split("_")[0]  # weight_kg -> weight, waist_cm -> waist
            if stored is None:
                form[key] = ""
            elif kind == "weight":
                form[key] = units.weight_number(stored, system)
            else:
                form[key] = units.length_number(stored, system)
        return form

    def _validate(self, form, user):
        """Read the form in the user's units and return (values in metric, errors)."""
        system = user.units
        errors = []
        clean = {}

        day, error = parse_date(form.get("date"), label="Measurement date")
        if error:
            errors.append(error)
        clean["date"] = day.isoformat() if day else ""

        low, high = units.value_range("weight", system)
        weight, error = parse_number(form.get("weight"), low, high,
                                     label=f"Weight ({units.label('weight', system)})")
        if error:
            errors.append(error)
        clean["weight_kg"] = round(units.to_kg(weight, system), 1) if weight is not None else None

        low, high = units.value_range("length", system)
        for field, stored, label_text in (("waist", "waist_cm", "Waist"),
                                          ("chest", "chest_cm", "Chest"),
                                          ("hips", "hips_cm", "Hips")):
            text = (form.get(field) or "").strip()
            clean[stored] = None
            if not text:
                continue  # the three circumferences are optional
            value, error = parse_number(text, low, high,
                                        label=f"{label_text} ({units.label('length', system)})")
            if error:
                errors.append(error)
            else:
                clean[stored] = round(units.to_cm(value, system), 1)

        notes = (form.get("notes") or "").strip()
        if len(notes) > Measurement.NOTES_MAX:
            errors.append(f"Notes must be at most {Measurement.NOTES_MAX} characters.")
        clean["notes"] = notes
        return clean, errors
