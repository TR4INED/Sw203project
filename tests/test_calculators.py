"""FR-25: a calculators page with BMI, BMR, TDEE and one-rep max, one strategy per formula."""
import pytest

from services import calculators
from services.calculators import FormulaStrategy

PROFILE = {"name": "Test User", "birth_date": "2000-05-14", "sex": "male",
           "height_cm": "175", "weight_kg": "70", "activity_level": "moderate"}
FORM = {"weight": "70", "height": "175", "age": "30", "sex": "male",
        "activity_level": "moderate", "lift_weight": "100", "reps": "5"}


# --------------------------------------------------------------- the strategies
def test_each_formula_is_a_strategy_and_they_are_looked_up_by_key():
    assert all(isinstance(formula, FormulaStrategy) for formula in calculators.FORMULAS)
    assert [formula.key for formula in calculators.FORMULAS] == ["bmi", "bmr", "tdee", "one_rep_max"]
    assert calculators.strategy_for("bmi").label.startswith("Body mass index")
    assert calculators.strategy_for("not-a-formula") is None


def test_the_formulas_are_calculated_correctly():
    inputs = {"weight_kg": 70.0, "height_cm": 175.0, "age": 30, "sex": "male",
              "activity_level": "moderate", "lift_kg": 100.0, "reps": 5}
    answers = {answer["key"]: answer["display"] for answer in calculators.results(inputs, "metric")}
    assert answers["bmi"] == "22.9"                       # 70 / 1.75^2
    assert answers["bmr"] == "1649 kcal/day"              # 10*70 + 6.25*175 - 5*30 + 5
    assert answers["tdee"] == "2556 kcal/day"             # the BMR times 1.55
    assert answers["one_rep_max"] == "116.7 kg"           # 100 * (1 + 5/30)


def test_bmr_is_lower_for_the_same_woman():
    inputs = {"weight_kg": 70.0, "height_cm": 175.0, "age": 30, "sex": "female",
              "activity_level": "moderate"}
    answers = {answer["key"]: answer for answer in calculators.results(inputs, "metric")}
    assert answers["bmr"]["display"] == "1483 kcal/day"   # 161 lower than the male figure
    assert answers["tdee"]["display"] == "2299 kcal/day"


def test_bmi_categories_follow_the_usual_bands():
    assert calculators.Bmi.category(17.0) == "Underweight"
    assert calculators.Bmi.category(22.0) == "Healthy range"
    assert calculators.Bmi.category(27.0) == "Overweight"
    assert calculators.Bmi.category(34.0) == "Obese range"


def test_a_formula_without_its_inputs_is_reported_as_not_available():
    answers = {answer["key"]: answer for answer in calculators.results({"weight_kg": 70.0,
                                                                       "height_cm": 175.0})}
    assert answers["bmi"]["available"] is True
    assert answers["bmr"]["available"] is False
    assert "age and sex" in answers["bmr"]["detail"]
    assert answers["one_rep_max"]["available"] is False


def test_the_one_rep_max_is_shown_in_the_users_units():
    inputs = {"weight_kg": 100.0, "lift_kg": 100.0, "reps": 5}
    answers = {answer["key"]: answer["display"] for answer in calculators.results(inputs, "imperial")}
    assert answers["one_rep_max"] == "257.3 lb"


# ------------------------------------------------------------------- the page
def test_the_page_starts_from_the_profile(logged_in):
    logged_in.post("/profile", data=PROFILE)
    page = logged_in.get("/calculators").get_data(as_text=True)
    assert 'value="70"' in page and 'value="175"' in page
    assert 'value="male" selected' in page and 'value="moderate" selected' in page
    assert "Your results" not in page


def test_the_page_answers_all_four_formulas(logged_in):
    logged_in.post("/profile", data=PROFILE)
    response = logged_in.post("/calculators", data=FORM)
    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert "Your results" in page
    assert "22.9" in page and "1649 kcal/day" in page and "2556 kcal/day" in page
    assert "116.7 kg" in page
    assert "Epley estimate" in page


def test_the_one_rep_max_is_optional(logged_in):
    form = dict(FORM, lift_weight="", reps="")
    page = logged_in.post("/calculators", data=form).get_data(as_text=True)
    assert "22.9" in page
    assert "Enter the weight you lifted and the repetitions you did to see this." in page


def test_a_half_filled_one_rep_max_is_refused(logged_in):
    response = logged_in.post("/calculators", data=dict(FORM, reps=""))
    assert response.status_code == 400
    assert "enter both the weight you lifted and the repetitions" in response.get_data(as_text=True)


def test_invalid_inputs_are_refused(logged_in):
    response = logged_in.post("/calculators", data=dict(FORM, weight="", age="3", sex="", activity_level=""))
    assert response.status_code == 400
    page = response.get_data(as_text=True)
    assert "Weight (kg) is required." in page
    assert "Age must be at least 10." in page
    assert "Choose a sex: male or female. BMR needs it." in page
    assert "Choose an activity level. TDEE needs it." in page


def test_an_impossible_measurement_is_refused(logged_in):
    response = logged_in.post("/calculators", data=dict(FORM, height="300"))
    assert response.status_code == 400
    assert "Height (cm) must be at most 260." in response.get_data(as_text=True)


def test_imperial_inputs_are_converted_before_the_formulas_run(logged_in):
    logged_in.post("/profile", data={"name": "Test User", "units": "imperial"})
    form = {"weight": "154", "height": "69", "age": "30", "sex": "male",
            "activity_level": "moderate", "lift_weight": "220", "reps": "5"}
    page = logged_in.post("/calculators", data=form).get_data(as_text=True)
    assert "22.7" in page                     # 69.9 kg at 175.3 cm
    assert "lb" in page                       # the one-rep max comes back in pounds
    assert "Weight (lb)" in page


def test_the_page_asks_in_the_users_units(logged_in):
    logged_in.post("/profile", data={"name": "Test User", "units": "imperial"})
    page = logged_in.get("/calculators").get_data(as_text=True)
    assert "Weight (lb)" in page and "Height (in)" in page


def test_the_calculators_page_requires_login(client):
    response = client.get("/calculators")
    assert response.status_code == 302 and "/login" in response.headers["Location"]
