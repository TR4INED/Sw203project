"""CalculatorView: the calculators page."""
from flask import render_template

from services import calculators, units
from services.calculators import ACTIVITY_FACTORS


class CalculatorView:
    @staticmethod
    def calculator_page(user, form=None, errors=None, results=None):
        system = units.normalise(user.units)
        return render_template(
            "calculators/index.html", user=user, form=form or {}, errors=errors or [],
            results=results, formulas=calculators.FORMULAS, activity_levels=ACTIVITY_FACTORS,
            system=system, unit_labels=units.labels(system))
