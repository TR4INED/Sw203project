"""Calculators: BMI, BMR, TDEE and one-rep max, one Strategy per formula (FR-25).

Each formula is a class with a single `calculate(inputs)` method, and FORMULAS lists them
in the order the page shows them. A new formula is a new class and one entry in FORMULAS;
nothing else changes, and no page needs a new branch.

Every formula works in metric, because that is how the values are stored. The controller
converts what the user typed in their own unit system (FR-21), and `results()` puts the
answer back into that system for the page.
"""
from services import units

# How much more energy a day costs at each activity level (the usual TDEE multipliers).
ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very active": 1.9,
}


class FormulaStrategy:
    """One formula: what it is called, what it needs, and how it is calculated."""

    key = None
    label = ""
    needs = ""  # the inputs it needs, in words, for the "not available yet" message

    def calculate(self, inputs):
        """Return {'value': number, 'unit': text, 'detail': text}, or None when an input is missing."""
        raise NotImplementedError


class Bmi(FormulaStrategy):
    """Body mass index: weight in kilograms over height in metres squared."""

    key = "bmi"
    label = "Body mass index (BMI)"
    needs = "your height and weight"

    CATEGORIES = ((18.5, "Underweight"), (25.0, "Healthy range"),
                  (30.0, "Overweight"), (None, "Obese range"))

    def calculate(self, inputs):
        weight, height = inputs.get("weight_kg"), inputs.get("height_cm")
        if not weight or not height:
            return None
        bmi = weight / ((height / 100.0) ** 2)
        return {"value": round(bmi, 1), "unit": "", "detail": f"{self.category(bmi)} for an adult."}

    @classmethod
    def category(cls, bmi):
        for limit, name in cls.CATEGORIES:
            if limit is None or bmi < limit:
                return name
        return "Obese range"


class Bmr(FormulaStrategy):
    """Basal metabolic rate with the Mifflin-St Jeor equation, in kcal per day."""

    key = "bmr"
    label = "Basal metabolic rate (BMR)"
    needs = "your height, weight, age and sex"

    def calculate(self, inputs):
        weight, height = inputs.get("weight_kg"), inputs.get("height_cm")
        age, sex = inputs.get("age"), inputs.get("sex")
        if not weight or not height or not age or sex not in ("male", "female"):
            return None
        bmr = 10 * weight + 6.25 * height - 5 * age + (5 if sex == "male" else -161)
        return {"value": int(round(bmr)), "unit": "kcal/day",
                "detail": "Mifflin-St Jeor estimate of the energy your body uses at rest."}


class Tdee(FormulaStrategy):
    """Total daily energy expenditure: the BMR multiplied by the activity factor."""

    key = "tdee"
    label = "Total daily energy expenditure (TDEE)"
    needs = "your height, weight, age, sex and activity level"

    def calculate(self, inputs):
        bmr = Bmr().calculate(inputs)
        factor = ACTIVITY_FACTORS.get(inputs.get("activity_level"))
        if bmr is None or factor is None:
            return None
        return {"value": int(round(bmr["value"] * factor)), "unit": "kcal/day",
                "detail": f"Your BMR times {factor}, the multiplier for a "
                          f"{inputs['activity_level']} activity level."}


class OneRepMax(FormulaStrategy):
    """One-rep max with the Epley formula: weight x (1 + repetitions / 30)."""

    key = "one_rep_max"
    label = "One-rep max (1RM)"
    needs = "the weight you lifted and the repetitions you did"

    def calculate(self, inputs):
        weight, reps = inputs.get("lift_kg"), inputs.get("reps")
        if not weight or not reps:
            return None
        return {"value": round(weight * (1 + reps / 30.0), 1), "unit": "kg",
                "detail": "Epley estimate of the most you could lift once, from a set of "
                          f"{reps} repetition(s)."}


FORMULAS = (Bmi(), Bmr(), Tdee(), OneRepMax())


def strategy_for(key):
    """The strategy for a formula key, or None when the key is not supported."""
    for formula in FORMULAS:
        if formula.key == key:
            return formula
    return None


def results(inputs, system=None):
    """Every formula's answer for these inputs, ready for the page.

    A formula whose inputs are missing is reported as not available, with a hint saying
    what it needs, so one missing value never hides the answers that could be given.
    """
    answers = []
    for formula in FORMULAS:
        answer = formula.calculate(inputs)
        if answer is None:
            answers.append({"key": formula.key, "label": formula.label, "available": False,
                            "display": "", "detail": f"Enter {formula.needs} to see this."})
            continue
        answers.append({"key": formula.key, "label": formula.label, "available": True,
                        "display": _display(answer, system), "detail": answer["detail"]})
    return answers


def _display(answer, system):
    """The number with its unit, in the user's own system (FR-21)."""
    if answer["unit"] == "kg":
        return units.format_weight(answer["value"], system)
    if answer["unit"]:
        return f"{answer['value']} {answer['unit']}"
    return f"{answer['value']}"
