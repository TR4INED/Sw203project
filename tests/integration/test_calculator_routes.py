"""Integration: the calculators route, driven through the test client."""
FORM = {"weight": "70", "height": "175", "age": "30", "sex": "male",
        "activity_level": "moderate", "lift_weight": "100", "reps": "5"}


# --------------------------------------------------------------- route test
def test_route_calculator_index(member, flow):
    flow.get("/calculators", expect="Calculators")


# ---------------------------------------------------------------- main flow
def test_the_page_starts_from_the_profile_and_answers_the_formulas(member, flow):
    flow.get("/calculators", expect='value="70"')       # the weight from the profile
    page = flow.post("/calculators", FORM, status=200)
    assert "Your results" in page
    assert "22.9" in page and "1649 kcal/day" in page and "116.7 kg" in page


# ---------------------------------------------------------- alternate flows
def test_an_invalid_form_is_refused(member, flow):
    flow.post("/calculators", dict(FORM, weight="", age="2"), status=400,
              expect="Weight (kg) is required.")


def test_a_half_filled_one_rep_max_is_refused(member, flow):
    flow.post("/calculators", dict(FORM, reps=""), status=400,
              expect="enter both the weight you lifted and the repetitions")


def test_a_profile_with_no_measurements_still_opens_the_page(auth, flow):
    auth.register_and_login()
    flow.get("/calculators", expect="BMI, BMR, TDEE and your one-rep max")
