from services.health_calculator import HealthCalculator


def test_estimate_uses_met_weight_and_hours():
    # running, medium: 9.8 MET x 70 kg x 0.5 h = 343 kcal
    assert HealthCalculator.estimate_calories("Running", 30, "medium", 70) == 343.0


def test_higher_intensity_burns_more():
    low = HealthCalculator.estimate_calories("cycling", 60, "low", 80)
    high = HealthCalculator.estimate_calories("cycling", 60, "high", 80)
    assert high > low


def test_no_estimate_for_unsupported_activity_or_missing_inputs():
    assert HealthCalculator.estimate_calories("chess", 30, "low", 70) is None
    assert HealthCalculator.estimate_calories("running", 30, "medium", None) is None
    assert HealthCalculator.estimate_calories("running", 0, "medium", 70) is None
    assert HealthCalculator.estimate_calories("running", 30, "extreme", 70) is None


def test_supported_activities():
    assert HealthCalculator.is_supported("  Yoga ")
    assert not HealthCalculator.is_supported("chess")
    assert "running" in HealthCalculator.supported_activities()
