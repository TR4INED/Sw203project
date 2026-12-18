"""CalculatorController: the BMI, BMR, TDEE and one-rep-max page (FR-25).

The page posts one form, the inputs are converted to metric once, and every formula runs
through services/calculators.py. Values are read and shown in the user's own unit system
(FR-21).
"""
from flask import request

from controllers.common.auth_utils import current_user
from controllers.common.form_utils import parse_number
from models.user import User
from services import calculators, units
from views.calculator_view import CalculatorView

# A lift can be much lighter than a body weight (a dumbbell press), so it has its own range.
LIFT_RANGE = {"metric": (1, 500), "imperial": (2, 1100)}


class CalculatorController:
    # ---------------------------------------------------------------- FR-25
    def index(self):
        user = current_user()
        if request.method == "GET":
            return CalculatorView.calculator_page(user, form=self._prefill(user))
        clean, errors = self._validate(request.form, user)
        if errors:
            return CalculatorView.calculator_page(user, form=request.form, errors=errors), 400
        return CalculatorView.calculator_page(
            user, form=request.form, results=calculators.results(clean, user.units))

    # ------------------------------------------------------------ helpers
    def _prefill(self, user):
        """Start from the profile, so a complete profile needs no retyping (FR-25)."""
        system = user.units
        return {
            "weight": units.weight_number(user.weight_kg, system),
            "height": units.height_number(user.height_cm, system),
            "age": "" if user.age is None else user.age,
            "sex": user.sex,
            "activity_level": user.activity_level,
            "lift_weight": "",
            "reps": "",
        }

    def _validate(self, form, user):
        """Read the form in the user's units and return (metric inputs, errors)."""
        system = user.units
        errors = []
        clean = {}

        low, high = units.value_range("weight", system)
        weight, error = parse_number(form.get("weight"), low, high,
                                     label=f"Weight ({units.label('weight', system)})")
        if error:
            errors.append(error)
        clean["weight_kg"] = round(units.to_kg(weight, system), 1) if weight is not None else None

        low, high = units.value_range("height", system)
        height, error = parse_number(form.get("height"), low, high,
                                     label=f"Height ({units.label('height', system)})")
        if error:
            errors.append(error)
        clean["height_cm"] = round(units.to_cm(height, system), 1) if height is not None else None

        age, error = parse_number(form.get("age"), 10, 120, integer=True, label="Age")
        if error:
            errors.append(error)
        clean["age"] = age

        sex = (form.get("sex") or "").strip().lower()
        if sex not in User.SEXES:
            errors.append("Choose a sex: male or female. BMR needs it.")
        clean["sex"] = sex

        level = (form.get("activity_level") or "").strip().lower()
        if level not in User.ACTIVITY_LEVELS:
            errors.append("Choose an activity level. TDEE needs it.")
        clean["activity_level"] = level

        clean["lift_kg"], clean["reps"] = self._lift(form, system, errors)
        return clean, errors

    @staticmethod
    def _lift(form, system, errors):
        """The one-rep-max inputs. Both are optional, but a half-filled pair is an error."""
        weight_text = (form.get("lift_weight") or "").strip()
        reps_text = (form.get("reps") or "").strip()
        if not weight_text and not reps_text:
            return None, None
        if not weight_text or not reps_text:
            errors.append("For the one-rep max, enter both the weight you lifted and the repetitions.")
            return None, None
        low, high = LIFT_RANGE[units.normalise(system)]
        weight, error = parse_number(weight_text, low, high,
                                     label=f"Weight lifted ({units.label('weight', system)})")
        if error:
            errors.append(error)
        reps, error = parse_number(reps_text, 1, 30, integer=True, label="Repetitions")
        if error:
            errors.append(error)
        if weight is None or reps is None:
            return None, None
        return round(units.to_kg(weight, system), 1), reps
