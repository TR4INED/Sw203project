"""HealthCalculator: calculations used by the controllers (calorie estimate for FR-07)."""


class HealthCalculator:
    # Approximate MET values (metabolic equivalent of task) by activity and intensity.
    MET_VALUES = {
        "walking": {"low": 2.8, "medium": 3.5, "high": 4.3},
        "running": {"low": 8.0, "medium": 9.8, "high": 11.8},
        "cycling": {"low": 4.0, "medium": 6.8, "high": 10.0},
        "swimming": {"low": 5.8, "medium": 8.3, "high": 9.8},
        "strength training": {"low": 3.5, "medium": 5.0, "high": 6.0},
        "yoga": {"low": 2.0, "medium": 2.8, "high": 4.0},
        "hiit": {"low": 6.0, "medium": 8.0, "high": 10.0},
        "rowing": {"low": 4.8, "medium": 7.0, "high": 8.5},
        "hiking": {"low": 4.5, "medium": 6.0, "high": 7.8},
        "dancing": {"low": 3.0, "medium": 5.0, "high": 7.3},
    }

    @classmethod
    def supported_activities(cls):
        return sorted(cls.MET_VALUES)

    @classmethod
    def is_supported(cls, activity):
        return (activity or "").strip().lower() in cls.MET_VALUES

    @classmethod
    def estimate_calories(cls, activity, minutes, intensity, weight_kg):
        """Calories burned = MET x weight (kg) x hours. Returns None when no estimate is possible."""
        activity = (activity or "").strip().lower()
        if activity not in cls.MET_VALUES or intensity not in cls.MET_VALUES[activity]:
            return None
        if not weight_kg or not minutes or minutes <= 0 or weight_kg <= 0:
            return None
        return round(cls.MET_VALUES[activity][intensity] * weight_kg * (minutes / 60.0), 1)
