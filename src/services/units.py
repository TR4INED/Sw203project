"""Units: metric or imperial, and the formatting every page that shows a measurement
uses (FR-21).

Values are stored in metric, always: users.csv keeps heightCm and weightKg, and
measurements.csv keeps weightKg, waistCm, chestCm and hipsCm. This module is the only
place that turns a stored metric value into the number and the label the user reads, and
the only place that turns a value typed in the user's own system back into metric. A
template asks for it through the filters installed in views/__init__.py, so no template
converts anything by hand.
"""

METRIC = "metric"
IMPERIAL = "imperial"
SYSTEMS = (METRIC, IMPERIAL)

KG_PER_POUND = 0.45359237
CM_PER_INCH = 2.54
KM_PER_MILE = 1.609344

# The label a value is shown with, per kind of measurement.
LABELS = {
    METRIC: {"weight": "kg", "height": "cm", "length": "cm", "distance": "km"},
    IMPERIAL: {"weight": "lb", "height": "in", "length": "in", "distance": "mi"},
}

# The range a value may take, in the unit the user typed it in: (minimum, maximum).
# They are the metric ranges converted, so both systems accept the same bodies.
RANGES = {
    METRIC: {"weight": (20, 400), "height": (50, 260), "length": (20, 300)},
    IMPERIAL: {"weight": (44, 880), "height": (20, 102), "length": (8, 118)},
}


def normalise(system):
    """The unit system named, or metric for anything missing or unknown."""
    return IMPERIAL if str(system or "").strip().lower() == IMPERIAL else METRIC


def label(kind, system=None):
    """The unit label for one kind of measurement: 'kg' or 'lb', 'cm' or 'in'."""
    return LABELS[normalise(system)][kind]


def labels(system=None):
    """Every label, for a page that shows more than one kind of measurement."""
    return dict(LABELS[normalise(system)])


def value_range(kind, system=None):
    """The accepted input range for a kind of measurement, in the user's own unit."""
    return RANGES[normalise(system)][kind]


# ------------------------------------------------------------------ conversions
def to_kg(value, system=None):
    """A weight typed in the user's system, as kilograms."""
    return value if normalise(system) == METRIC else value * KG_PER_POUND


def from_kg(kg, system=None):
    """A stored weight in kilograms, in the user's system."""
    return kg if normalise(system) == METRIC else kg / KG_PER_POUND


def to_cm(value, system=None):
    """A length typed in the user's system, as centimetres."""
    return value if normalise(system) == METRIC else value * CM_PER_INCH


def from_cm(cm, system=None):
    """A stored length in centimetres, in the user's system."""
    return cm if normalise(system) == METRIC else cm / CM_PER_INCH


def to_km(value, system=None):
    return value if normalise(system) == METRIC else value * KM_PER_MILE


def from_km(km, system=None):
    return km if normalise(system) == METRIC else km / KM_PER_MILE


# ------------------------------------------------------------------- formatting
def trim(value, decimals=1):
    """A number as short text: 72, 72.5, 158.7 (no trailing zeros)."""
    text = f"{value:.{decimals}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


_trim = trim  # the formatting helpers below read better with the short name


def format_weight(kg, system=None):
    """'72 kg' or '158.7 lb'. Empty text when there is no value."""
    if kg is None or kg == "":
        return ""
    return f"{_trim(from_kg(kg, system))} {label('weight', system)}"


def format_length(cm, system=None):
    """'80 cm' or '31.5 in'."""
    if cm is None or cm == "":
        return ""
    return f"{_trim(from_cm(cm, system))} {label('length', system)}"


def format_height(cm, system=None):
    """'178 cm', or feet and inches in the imperial system: '5 ft 10 in'."""
    if cm is None or cm == "":
        return ""
    if normalise(system) == METRIC:
        return f"{_trim(cm)} {label('height', system)}"
    total_inches = from_cm(cm, IMPERIAL)
    feet = int(total_inches // 12)
    inches = round(total_inches - feet * 12, 1)
    if inches >= 12:  # 11.96 inches rounds to 12, which is the next foot
        feet, inches = feet + 1, 0.0
    return f"{feet} ft {_trim(inches)} in"


def format_distance(km, system=None):
    """'5 km' or '3.1 mi'."""
    if km is None or km == "":
        return ""
    return f"{_trim(from_km(km, system))} {label('distance', system)}"


def weight_number(kg, system=None):
    """The weight as a bare number in the user's system, for a form field."""
    return "" if kg is None or kg == "" else _trim(from_kg(kg, system))


def height_number(cm, system=None):
    """The height as a bare number in the user's system, for a form field."""
    return "" if cm is None or cm == "" else _trim(from_cm(cm, system))


def length_number(cm, system=None):
    """A body length as a bare number in the user's system, for a form field."""
    return "" if cm is None or cm == "" else _trim(from_cm(cm, system))
