"""Small parsing helpers shared by the controllers."""
import math
from datetime import date, datetime


def parse_date(text, allow_future=False, label="Date"):
    """Return (date, None) or (None, error message)."""
    text = (text or "").strip()
    if not text:
        return None, f"{label} is required."
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None, f"{label} is not valid. Use the format YYYY-MM-DD."
    if not allow_future and parsed > date.today():
        return None, f"{label} cannot be in the future."
    return parsed, None


def parse_number(text, minimum=None, maximum=None, integer=False, label="Value"):
    """Return (number, None) or (None, error message). Empty text is an error."""
    text = (text or "").strip()
    if not text:
        return None, f"{label} is required."
    try:
        number = float(text)
    except ValueError:
        return None, f"{label} must be a number."
    if not math.isfinite(number):
        return None, f"{label} must be a number."
    if integer:
        if number != int(number):
            return None, f"{label} must be a whole number."
        number = int(number)
    if minimum is not None and number < minimum:
        return None, f"{label} must be at least {minimum}."
    if maximum is not None and number > maximum:
        return None, f"{label} must be at most {maximum}."
    return number, None
